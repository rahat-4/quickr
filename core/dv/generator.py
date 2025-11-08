from .fields import *
from core.dv import Model
from database.appdb.enums import FieldType


class DVGenerator:
    def __init__(self, model):
        self.instance = model

    async def String(self, field):
        _field = String()
        _field.nullable = field["nullable"]
        if field.get("max_length"):
            _field.max_length = field["max_length"]
        if field.get("min_length"):
            _field.min_length = field["min_length"]
        if field.get("unique"):
            _field.unique = True
        return _field

    async def Integer(self, field):
        _field = Integer()
        _field.nullable = field["nullable"]
        if field.get("unique"):
            _field.unique = True
        if "default" in field:
            _field.default = field["default"]
        if field["max_value"]:
            _field.max = field["max_value"]
        if field["min_value"]:
            _field.min = field["min_value"]
        return _field

    async def Boolean(self, field):
        _field = Boolean()
        _field.nullable = field["nullable"]
        if "default" in field and field["default"] is not None:
            _field.default = field["default"]
        return _field

    async def DateTime(self, field):
        _field = DateTime()
        _field.nullable = field["nullable"]
        if field.get("unique"):
            _field.unique = True
        return _field

    async def Date(self, field):
        _field = Date(only_date=True)
        _field.nullable = field["nullable"]
        if field.get("unique"):
            _field.unique = True
        return _field

    async def Float(self, field):
        _field = Float()
        _field.nullable = field["nullable"]
        if field.get("unique"):
            _field.unique = True
        if field.get("decimal_places"):
            _field.decimal_places = field["decimal_places"]
        if field.get("max_value"):
            _field.max = field["max_value"]
        if field.get("min_value"):
            _field.min = field["min_value"]
        if field.get("max_digit"):
            _field.max_digit = field["max_digit"]
        return _field

    async def Json(self, field):
        _field = Json()
        _field.nullable = field["nullable"]
        return _field

    async def Enum(self, field):
        _field = Enum(field["choices"])
        _field.nullable = field["nullable"]
        if field.get("unique"):
            _field.unique = True
        return _field

    async def foreign_key(self, field):
        _field = Integer()
        _field.nullable = field["nullable"]
        if field.get("unique"):
            _field.unique = True

        if field["nullable"]:
            _field.nullable = True
        return _field

    async def generate(self):
        fields = {}
        for name, field in self.instance._columns().items():
            if field.get("autoincrement"):
                continue
            if field.get("server_default"):
                continue
            if field["type"] == "String":
                _field = await self.String(field)
            elif field["type"] == "Integer":
                _field = await self.Integer(field)
            elif field["type"] == "Boolean":
                _field = await self.Boolean(field)
            elif field["type"] == "DateTime":
                _field = await self.DateTime(field)
            elif field["type"] == "Date":
                _field = await self.Date(field)
            elif field["type"] == "Float":
                _field = await self.Float(field)
            elif field["type"] == "JSON":
                _field = await self.Json(field)
            elif field["type"] == "Text":
                _field = await self.String(field)
            elif field["type"] == "foreignkey":
                _field = await self.foreign_key(field)
            elif field["type"] == "Enum":
                _field = await self.Enum(field)
            else:
                continue
            fields[name] = _field

        return type(self.instance.__name__, (Model,), fields)
