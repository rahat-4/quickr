from database.appdb.models import Model
from database.datadb import db
from .base import BaseTableMixin
from . import Table


class GenerateTable:
    def __init__(self, table_id):
        self.table_id = table_id

    async def generate(self):
        model = await Model.objects.select_related("fields", "database").find_one(
            {"id": {"filter": "exact", "value": self.table_id}}
        )
        fields = model.fields
        field_dict = await self.__fields(fields)
        field_dict["__tablename__"] = model.name
        field_dict["__database__"] = await db.getdb(model.database.name)
        return type(
            f"{model.name}Table",
            (Table,),
            field_dict,
        )

    async def __fields(self, fields):
        field_dict = {}
        for field in fields:
            details = {
                "type": (field_type := field.field_type.value),
                "primary": field.primary,
                "nullable": not field.required,
                "unique": field.unique,
                "autoincrement": field.auto_increment,
                # "onupdate": coll.onupdate,
                "default": field.default,
            }

            # default = getattr(coll, "default", None)
            # if default:
            #     details["default"] = coll.default.__dict__.get("arg", None)

            if field_type == "String":
                details["max_length"] = field.max_length
                details["min_length"] = field.min_length
            # elif coll_type == "DateTime":
            #     details["timezone"] = coll.type.timezone
            # elif coll_type == "Enum":
            # details["choices"] = coll.type.enums  # Enum choices
            elif coll_type == "Integer":
                details["max_value"] = field.max_value
                details["min_value"] = field.min_value
            elif coll_type == "Float":
                details["max_value"] = field_type.max_value
                details["min_value"] = field_type.min_value
                details["decimal_places"] = field_type.decimal_places
                # details["max_digit"] = field_type.max_digit
            # if len(list(coll.foreign_keys)) > 0:
            #     details.update(
            #         {
            #             "type": "foreignkey",
            #             "reference": list(coll.foreign_keys)[0].target_fullname.split(
            #                 "."
            #             )[0],
            #         }
            #     )
            field_dict[field.name] = details

        return field_dict
