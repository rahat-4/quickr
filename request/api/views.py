"""
Title: Add CrudApiView views
Author: Mainul Islam Rahat
Datetime: 24-09-2024 11:55 am
dependencies: 
"""

from aiohttp import web

from request.api.restapi import ApiView

from core.dv import Model
from core.dv import fields

from database.appdb import DBAction

from database.appdb.models import Endpoint

from sqlalchemy.inspection import inspect

from core.dv.fields.validators import *


class Address(Model):
    city = fields.String()
    state = fields.String(nullable=True)


"""class User(Model):
    name = fields.String(max_length=10)
    age = fields.Integer(min=18, max=100)
    active = fields.Boolean(default=False)
    address = fields.Embedded(reference=Address, nullable=False)"""


class User(Model):
    name = fields.String(
        required=True, max_length=9, choices=["Alice", "Bob", "Charlie"]
    )
    age = fields.Integer(min=18, max=100)

    active = fields.Boolean(default=False)

    email = fields.EmailField(
        required=True, blacklist_domain=["example.com"], whitelist_domain=["valid.com"]
    )

    phone_field = fields.PhoneField(min_length=10, max_length=15, country_code="+880")

    address = fields.Embedded(reference=Address, nullable=False)

    date_of_birth = fields.DateTime(nullable=True, not_future=True)

    website = fields.UrlField(
        nullable=True,
        blacklist_domain=["example.com"],
        whitelist_domain=["valid.com", "mywebsite.com"],
    )
    hobbies = fields.List(
        field=fields.String(max_length=30), min_item=2, max_item=5, unique_item=True
    )


# class IncomingView(ApiView):

#     async def get(self, *args, **kwargs):
#         data = {"name": "test"}
#         return web.json_response(data)

#     async def post(self, *args, **kwargs):
#         path = self.request.path
#         api = await DBAction().get(Endpoint, path=path)
#         if not api:
#             raise web.HTTPNotFound()
#         data = await self._content
#         user = User(**data)
#         await user.validate()
#         if user.errors:
#             return web.json_response({"error": user.errors}, status=422)
#         return web.json_response(user.validated_data)


def model_to_metadata(model):
    """
    Extract model metadata (fields, types, nullable, etc.) in the required format.
    """
    mapper = inspect(model)
    table_name = model.__tablename__

    fields = {}

    for column in mapper.columns:
        column_info = {
            "type": str(column.type),
            "nullable": column.nullable,
        }

        if hasattr(column.type, "length"):
            column_info["length"] = column.type.length

        if column.default is not None:
            column_info["default"] = (
                str(column.default.arg) if column.default.is_scalar else None
            )

        fields[column.name] = column_info

    return {"model": table_name, "fields": fields}


def get_all_models_via_registry(base_class):
    """
    Get all model classes registered in SQLAlchemy by inspecting the mapper registry.
    """
    return [mapper.class_ for mapper in base_class.registry.mappers]
