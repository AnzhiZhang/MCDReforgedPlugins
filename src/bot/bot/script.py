import math
import ntpath
import os
import threading
import time
from typing import Callable, Iterator, List, NamedTuple, Union

from bot.exceptions import *

SCRIPTS_FOLDER_NAME = 'scripts'
SPAWN_TRIGGER = 'spawn'
BEFORE_KILL_TRIGGER = 'before_kill'


class ScriptSyntaxError(ValueError):
    def __init__(self, line_number: int, message: str):
        super().__init__(f'line {line_number}: {message}')
        self.line_number = line_number


class Action(NamedTuple):
    command: str


class Wait(NamedTuple):
    seconds: float


class Loop(NamedTuple):
    count: int
    body: list


Step = Union[Action, Wait, Loop]


def get_script_path(data_folder: str, bot_name: str, trigger: str) -> str:
    """
    Get the path of a trigger script file of a bot.
    :param data_folder: Data folder of the plugin.
    :param bot_name: Full name of the bot.
    :param trigger: Trigger name.
    :return: Path of the script file.
    """
    return os.path.join(
        data_folder, SCRIPTS_FOLDER_NAME, bot_name, f'{trigger}.txt'
    )


def is_valid_script_name(script: str) -> bool:
    """
    Check if a custom script name is a plain file name.
    :param script: Script name.
    """
    # ntpath handles slashes, backslashes and drive letters on any platform
    return script not in ('', '.', '..') and ntpath.basename(script) == script


def list_custom_scripts(data_folder: str) -> List[str]:
    """
    List custom scripts in the global scripts folder.
    :param data_folder: Data folder of the plugin.
    :return: Sorted script names that can be used in the command.
    """
    try:
        with os.scandir(os.path.join(data_folder, SCRIPTS_FOLDER_NAME)) as it:
            names = [
                entry.name[:-len('.txt')] for entry in it
                if entry.name.endswith('.txt') and entry.is_file()
            ]
    except OSError:
        return []
    # the command argument can not contain spaces
    return sorted(
        name for name in names
        if is_valid_script_name(name) and ' ' not in name
    )


def load_custom_script(data_folder: str, script: str) -> List[Step]:
    """
    Read and parse a custom script in the global scripts folder.
    :param data_folder: Data folder of the plugin.
    :param script: Script name.
    :return: A list of steps.
    :raises ScriptNotExistsException: If the script does not exist.
    :raises ScriptInvalidException: If the script is invalid or unreadable.
    """
    path = os.path.join(data_folder, SCRIPTS_FOLDER_NAME, f'{script}.txt')
    if not is_valid_script_name(script) or not os.path.isfile(path):
        raise ScriptNotExistsException(script)
    try:
        return parse_script(__read_script(path))
    except FileNotFoundError:
        raise ScriptNotExistsException(script)
    except (OSError, ValueError) as e:
        raise ScriptInvalidException(script, str(e))


def parse_script(text: str) -> List[Step]:
    """
    Parse and validate a whole script.
    :param text: Script content.
    :return: A list of steps.
    :raises ScriptSyntaxError: If the script is invalid.
    """
    steps = []
    current = steps
    # opened loops: (line number, count, steps outside the loop)
    opened = []

    for line_number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue

        keyword, *args = line.split()
        if keyword == 'wait':
            current.append(Wait(__parse_wait(line_number, args)))
        elif keyword == 'for':
            count = __parse_for(line_number, args)
            opened.append((line_number, count, current))
            current = []
        elif keyword == 'end':
            if args:
                raise ScriptSyntaxError(line_number, '"end" takes no argument')
            if not opened:
                raise ScriptSyntaxError(line_number, '"end" without "for"')
            body = current
            _, count, current = opened.pop()
            # an empty loop does nothing, drop it to avoid busy looping
            if body:
                current.append(Loop(count, body))
        else:
            current.append(Action(line))

    if opened:
        raise ScriptSyntaxError(opened[-1][0], '"for" without "end"')
    return steps


def __parse_wait(line_number: int, args: List[str]) -> float:
    try:
        value, = args
        seconds = float(value)
    except ValueError:
        seconds = math.nan
    # NaN fails this check, the upper bound is the longest supported sleep
    if not 0 <= seconds <= threading.TIMEOUT_MAX:
        raise ScriptSyntaxError(
            line_number, 'usage: wait <seconds>, a non-negative number'
        )
    return seconds


def __parse_for(line_number: int, args: List[str]) -> int:
    try:
        value, = args
        count = int(value)
    except ValueError:
        count = 0
    if count <= 0:
        raise ScriptSyntaxError(
            line_number, 'usage: for <count>, a positive integer'
        )
    return count


def __read_script(path: str) -> str:
    # utf-8-sig also accepts files with BOM
    with open(path, encoding='utf-8-sig') as f:
        return f.read()


def load_script(path: str) -> List[Step]:
    """
    Read and parse a script file.
    :param path: Path of the script file.
    :return: A list of steps, empty if the file does not exist.
    """
    try:
        text = __read_script(path)
    except FileNotFoundError:
        return []
    return parse_script(text)


def __iter_steps(steps: List[Step]) -> Iterator[Union[Action, Wait]]:
    for step in steps:
        if isinstance(step, Loop):
            for _ in range(step.count):
                yield from __iter_steps(step.body)
        else:
            yield step


def execute_script(
        steps: List[Step],
        run_action: Callable[[str], None],
        is_active: Callable[[], bool]
) -> bool:
    """
    Execute a parsed script, blocks until it is finished.
    :param steps: Steps of the script.
    :param run_action: Function to run an action.
    :param is_active: Checked before each step, stop the script if it is False.
    :return: True if the script is finished, False if it is stopped.
    """
    for step in __iter_steps(steps):
        if not is_active():
            return False
        if isinstance(step, Wait):
            time.sleep(step.seconds)
        else:
            run_action(step.command)
    return True
