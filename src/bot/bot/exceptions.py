__all__ = [
    'IllegalDimensionException',
    'IllegalListIndexException',
    'IllegalActionIndexException',
    'IllegalTagIndexException',
    'TagNotExistsException',
    'ScriptNotExistsException',
    'ScriptInvalidException',
    'BotAlreadyExistsException',
    'BotNotExistsException',
    'BotOnlineException',
    'BotOfflineException',
    'BotAlreadySavedException',
    'BotNotSavedException',
]


class IllegalDimensionException(Exception):
    def __init__(self, dimension: str):
        super().__init__(f'Dimension {dimension} is illegal')
        self.dimension = dimension


class IllegalListIndexException(IndexError):
    def __init__(self, index: int):
        super().__init__(f'List index {index} out of range')
        self.index = index


class IllegalActionIndexException(IndexError):
    def __init__(self, index: int):
        super().__init__(f'Action index {index} out of range')
        self.index = index


class IllegalTagIndexException(IndexError):
    def __init__(self, index: int):
        super().__init__(f'Tag index {index} out of range')
        self.index = index


class TagNotExistsException(Exception):
    def __init__(self, tag: str):
        super().__init__(f'Tag {tag} does not exists')
        self.tag = tag


class ScriptNotExistsException(Exception):
    def __init__(self, script: str):
        super().__init__(f'Script {script} does not exists')
        self.script = script


class ScriptInvalidException(Exception):
    def __init__(self, script: str, reason: str):
        super().__init__(f'Script {script} is invalid: {reason}')
        self.script = script
        self.reason = reason


class BotException(Exception):
    def __init__(self, msg: str, name: str):
        super().__init__(msg)
        self.__name = name

    @property
    def name(self):
        return self.__name


class BotAlreadyExistsException(BotException):
    def __init__(self, name: str):
        super().__init__(f'Bot {name} is already exists!', name)


class BotNotExistsException(BotException):
    def __init__(self, name: str):
        super().__init__(f'Bot {name} is not exists!', name)


class BotOnlineException(BotException):
    def __init__(self, name: str):
        super().__init__(f'Bot {name} is online!', name)


class BotOfflineException(BotException):
    def __init__(self, name: str):
        super().__init__(f'Bot {name} is offline!', name)


class BotAlreadySavedException(BotException):
    def __init__(self, name: str):
        super().__init__(f'Bot {name} is already saved!', name)


class BotNotSavedException(BotException):
    def __init__(self, name: str):
        super().__init__(f'Bot {name} is not saved!', name)
