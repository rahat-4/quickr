from .inspect import Inspector


class InspectorFactory:
    @staticmethod
    def get_inspector(engine, dbid=None):
        return Inspector(engine, dbid)
