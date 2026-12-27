from mcdreforged.api.types import PluginServerInterface

from .config import Config
from .handler import LLMHandler


def on_load(server: PluginServerInterface, prev_module):
    config = server.load_config_simple(
        target_class=Config,
        echo_in_console=False
    )
    server.register_server_handler(LLMHandler(config, server.logger))
