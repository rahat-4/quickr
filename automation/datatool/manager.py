from .calculation import calculation
from .datetime import datetime
from .textify import textify
from .logical import logical
from .json_operator import json_operator


class DataToolManager:
    def __init__(self):
        self.data_tools = {}

    def register_data_tool(self, data_tool_class):
        for name, data_tool in data_tool_class.__class__.__dict__.items():
            _name = data_tool_class.__class__.__name__ + "." + name
            if callable(data_tool) and hasattr(data_tool, "conf"):
                self.data_tools[_name] = {
                    "conf": data_tool.conf,
                    "function": getattr(data_tool_class, name),
                }

    def get_tool(self, name):
        return self.data_tools.get(name)

    def tools(self):
        tools = {}
        for name, data_tool in self.data_tools.items():
            if not tools.get(name.split(".")[0]):
                tools[name.split(".")[0]] = {}
            tools[name.split(".")[0]][name.split(".")[1]] = data_tool.get(
                "function"
            ).conf
            tools[name.split(".")[0]][name.split(".")[1]]["label"] = name.split(".")[1]
            tools[name.split(".")[0]][name.split(".")[1]]["name"] = name
        return tools

    def get_execute_handler(self, name):
        return self.get_tool(name).get("function")

    def execute(self, tool_name, *args, **kwargs):
        tool = self.get_tool(tool_name)
        func = tool["function"]
        return func(*args, **kwargs)


manager = DataToolManager()
manager.register_data_tool(calculation)
manager.register_data_tool(datetime)
manager.register_data_tool(textify)
manager.register_data_tool(logical)
manager.register_data_tool(json_operator)