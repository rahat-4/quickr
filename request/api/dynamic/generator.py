from core.dv.fields import *
from core.dv import Model
from database.appdb.enums import FieldType


class PayloadGenerator:
    def __init__(self, payload, fields):
        self.instance = payload
        self.fields = fields

    async def String(self, field):
        _field = String()
        _field.nullable = not field.required
        if field.max_length:
            _field.max_length = field.max_length
        if field.min_length:
            _field.min_length = field.min_length
        return _field

    async def Integer(self, field):
        _field = Integer()
        _field.nullable = not field.required
        if field.default:
            try:
                _field.default = int(field.default)
            except:
                pass
        if field.max_value:
            _field.max = field.max_value
        if field.min_value:
            _field.min = field.min_value
        return _field

    async def Boolean(self, field):
        _field = Boolean()
        _field.nullable = not field.required
        # if "default" in field and field["default"] is not None:
        #     _field.default = field["default"]
        return _field

    async def DateTime(self, field):
        _field = DateTime()
        _field.nullable = not field.required
        # if field.get("unique"):
        #     _field.unique = True
        return _field

    async def Date(self, field):
        _field = Date(only_date=True)
        _field.nullable = not field.required
        # if field.get("unique"):
        #     _field.unique = True
        return _field

    async def Float(self, field):
        _field = Float()
        _field.nullable = not field.required
        if field.default:
            try:
                _field.default = int(field.default)
            except:
                pass
        if field.decimal_places:
            _field.decimal_places = field.decimal_places
        if field.max_value:
            _field.max = field.max_value
        if field.min_value:
            _field.min = field.min_value
        # if field.gmax_digit"):
        #     _field.max_digit = field["max_digit"]
        return _field

    async def Json(self, field):
        _field = Json()
        _field.nullable = not field.required
        return _field

    async def Enum(self, field):
        _field = Enum(field["choices"])
        _field.nullable = field["nullable"]
        if field.get("unique"):
            _field.unique = True
        return _field

    async def foreign_key(self, field):
        _field = Integer()
        _field.nullable = not field.required
        if field.get.unique:
            _field.unique = True
        return _field

    async def generate(self):
        fields = {}
        async for field in self.fields:
            name = field.name
            field_type = field.field_type.value
            if field_type == "String":
                _field = await self.String(field)
            elif field_type == "Integer":
                _field = await self.Integer(field)
            elif field_type == "Boolean":
                _field = await self.Boolean(field)
            elif field_type == "DateTime":
                _field = await self.DateTime(field)
            elif field_type == "Date":
                _field = await self.Date(field)
            elif field_type == "Float":
                _field = await self.Float(field)
            elif field_type == "JSON":
                _field = await self.Json(field)
            elif field_type == "Text":
                _field = await self.String(field)
            elif field_type == "foreignkey":
                _field = await self.foreign_key(field)
            elif field_type == "Enum":
                _field = await self.Enum(field)
            else:
                continue
            fields[name] = _field
        return type(self.instance.name, (Model,), fields)
