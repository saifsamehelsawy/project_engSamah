import importlib
import os
from .plugin_interface import PluginInterface

def load_plugins(app):
    plugins_dir = os.path.dirname(__file__)
    for filename in os.listdir(plugins_dir):
        if filename.endswith('_plugin.py'):
            module_name = filename[:-3]
            try:
                module = importlib.import_module(f'app.plugins.{module_name}')
                if hasattr(module, 'Plugin'):
                    plugin = module.Plugin()
                    if isinstance(plugin, PluginInterface):
                        plugin.initialize(app)
                        print(f"Loaded plugin: {module_name}")
            except Exception as e:
                print(f"Error loading plugin {module_name}: {str(e)}") 