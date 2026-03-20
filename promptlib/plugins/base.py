from abc import ABC, abstractmethod
from typing import Any

class BasePlugin(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def version(self) -> str:
        pass

    @abstractmethod
    def initialize(self, app: Any) -> None:
        pass

class PluginManager:
    def __init__(self, app):
        self.app = app
        self.plugins = {}

    def register(self, plugin: BasePlugin):
        plugin.initialize(self.app)
        self.plugins[plugin.name] = plugin
        print(f"Plugin {plugin.name} ({plugin.version}) registered.")
