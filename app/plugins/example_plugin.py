from .plugin_interface import PluginInterface

class Plugin(PluginInterface):
    def initialize(self, app):
        print("Example plugin initialized!")
        @app.route('/plugin-example')
        def plugin_example():
            return "This is an example plugin route!"
    def get_name(self):
        return "Example Plugin" 