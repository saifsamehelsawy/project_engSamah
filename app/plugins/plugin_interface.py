from abc import ABC, abstractmethod

class PluginInterface(ABC):
    @abstractmethod
    def initialize(self, app):
        pass

    @abstractmethod
    def get_name(self):
        pass 