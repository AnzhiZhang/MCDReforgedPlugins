import asyncio
import weakref
from itertools import count

from fastapi import FastAPI, HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from mcdreforged import PluginCommandSource, RTextBase, ServerInterface
from mcdreforged.api.types import PluginServerInterface
from mcdreforged.utils import misc_utils
from mcdreforged.utils.string_utils import clean_minecraft_color_code
from mcdreforged.utils.types.message import MessageText
from pydantic import BaseModel, Field
from typing_extensions import override

from .config import Config

app = FastAPI()
bearer_scheme = HTTPBearer()

__server: PluginServerInterface
__config: Config
__reply_counter = count(1)


class _ReplyHolder:
    def __init__(self):
        self.replies: list[str] = []
        self.done_event = asyncio.Event()
        self.closed = False


class FastAPICommandSource(PluginCommandSource):
    def __init__(self, server: ServerInterface):
        super().__init__(server)
        self.holder = _ReplyHolder()
        holder = self.holder
        loop = asyncio.get_running_loop()

        def set_done():
            try:
                loop.call_soon_threadsafe(holder.done_event.set)
            except RuntimeError:
                pass

        self._finalize = weakref.finalize(self, set_done)

    @override
    def reply(self, message: MessageText, **kwargs) -> None:
        if self.holder.closed:
            self.get_server().logger.warning(
                'Reply received after HTTP response, message dropped'
            )
            misc_utils.print_text_to_console(self.get_server().logger, message)
            return
        message_text = (
            message.to_plain_text()
            if isinstance(message, RTextBase) else message
        )
        self.holder.replies.append(clean_minecraft_color_code(message_text))


class ExecuteRequest(BaseModel):
    command: str
    timeout: int = Field(default=10000, ge=0)


def verify_token(
        credentials: HTTPAuthorizationCredentials = Security(bearer_scheme)
):
    if credentials.credentials != __config.token:
        raise HTTPException(status_code=401, detail="Invalid token")
    return credentials.credentials


@app.post("/execute")
async def execute_command(
        request: ExecuteRequest,
        _token: str = Security(verify_token),
):
    reply_id = next(__reply_counter)
    source = FastAPICommandSource(__server)
    holder = source.holder
    __server.execute_command(request.command, source)
    del source

    try:
        await asyncio.wait_for(
            holder.done_event.wait(),
            timeout=request.timeout / 1000
        )
    except asyncio.TimeoutError:
        __server.logger.info(
            f"source.reply timeout, {len(holder.replies)} line(s) reply "
            f"will be response, reply_id: {reply_id}"
        )

    is_finished = holder.done_event.is_set()
    holder.closed = True
    return {
        "status": "ok",
        "command": request.command,
        "reply": {
            "id": reply_id,
            "is_finished": is_finished,
            "messages": list(holder.replies),
        }
    }


def on_load(server: PluginServerInterface, prev_module):
    # mount if fastapi_mcdr is ready
    global __server, __config
    __server = server
    __config = server.load_config_simple(target_class=Config)

    fastapi_mcdr = server.get_plugin_instance('fastapi_mcdr')
    if fastapi_mcdr is not None and fastapi_mcdr.is_ready():
        mount_app(server)

    server.register_event_listener(
        fastapi_mcdr.COLLECT_EVENT,
        mount_app
    )


def on_unload(server: PluginServerInterface):
    # save plugin id and fastapi_mcdr instance
    id_ = server.get_self_metadata().id
    fastapi_mcdr = server.get_plugin_instance('fastapi_mcdr')

    # unmount app
    fastapi_mcdr.unmount(id_)


def mount_app(server: PluginServerInterface):
    # save plugin id and fastapi_mcdr instance
    id_ = server.get_self_metadata().id
    fastapi_mcdr = server.get_plugin_instance('fastapi_mcdr')

    # mount app
    fastapi_mcdr.mount(id_, app)
