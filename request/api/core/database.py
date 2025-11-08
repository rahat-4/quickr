from core.routing import router
from request.api.restapi import ApiView
from aiohttp import web
from database.appdb import DBAction

from core.dv import Model
from core.dv import fields

from database.datadb import db
from database.table import Table
from database.appdb.models import Database as DBModel, Field, Model as ModelTable
from database.inspector.inspect import Inspector
from database.inspector.db import InspectorFactory

import time
from database.datadb import db, Database
from database.appdb.models import Database as DBModel
from core.dv.generator import DVGenerator


from datetime import datetime


class Database(Model):
    name = fields.String(min_length=3)
    dbname = fields.String()
    dialect = fields.String(choices=["postgresql", "mysql"])
    username = fields.String()
    password = fields.String()
    host = fields.String()
    port = fields.String()


class DatabaseView(ApiView):
    async def get_tables(self, name):
        connector = await db.getdb(name)
        inspector = InspectorFactory.get_inspector(connector.engine())
        tables = await inspector.tables()  # Await the result
        return tables

    async def post(self):
        serializer = await DVGenerator(DBModel).generate()
        payload = serializer(**await self._content)
        await payload.validate(table=DBModel)
        if payload.errors:
            return web.json_response({"error": payload.errors}, status=422)
        connected, message = await db.handler(**payload.validated_data)
        if not connected:
            return web.json_response({"error": message}, status=500)
        if self.request.query.get("save") == "true":
            get_database = DBModel.objects.find(
                {
                    "name": {"filter": "exact", "value": payload.name},
                }
            )
            if await get_database.exists():
                return web.json_response(
                    {"error": "Database already exists with the same name."}, status=409
                )
            else:
                res = await DBModel.objects.insert(**payload.validated_data)
                databases = await db.reload(force=True)
                tables = await self.get_tables(payload.name)
                return web.json_response({"tables": tables})
        return web.json_response({"success": "Successfully connected."})

    async def put(self):
        id = self.request.query.get("id", None)
        if not id:
            return web.json_response({"error": "id is required in query."}, status=400)
        serializer = await DVGenerator(DBModel).generate()
        payload = serializer(**await self._content)
        old_database = DBModel.objects.find(
            {
                "id": {"filter": "exact", "value": id},
            }
        )
        if not await old_database.exists():
            return web.json_response({"error": "Database not found."}, status=404)
        await payload.validate(
            partial=True, table=DBModel, instance=await old_database.first()
        )
        if payload.errors:
            return web.json_response({"error": payload.errors}, status=422)
        if not payload.validated_data:
            return web.json_response({"error": "Nothing to update."}, status=422)
        data = await (await old_database.first()).__json__
        data.update(payload.validated_data)
        connected, message = await db.handler(**data)
        if not connected:
            return web.json_response({"error": message}, status=500)
        updated = await DBModel.objects.update(id=id, **payload.validated_data)
        await db.reload(force=True)
        return web.json_response(await updated.__json__)

    async def delete(self):
        id = self.request.query.get("id", None)
        if not id:
            return web.json_response({"error": "id is required in query."}, status=400)
        database = DBModel.objects.find(
            {
                "id": {"filter": "exact", "value": id},
            }
        )
        if not await database.exists():
            return web.json_response({"error": "Database not found."}, status=404)
        deleted = await DBModel.objects.delete(id=id)
        await db.reload(force=True)
        return web.json_response({}, status=204)

    async def get(self):
        id = self.request.query.get("id", None)
        if id:
            database = await DBModel.objects.find_one(
                {"id": {"filter": "exact", "value": id}}
            )
            if not database:
                return web.json_response({"error": "Database not found."}, status=404)
            return web.json_response(await database.__json__)
        database = await DBModel.objects.find()
        return web.json_response(await database.__json__)


"""
class TestApi(ApiView):

    async def get(self):
        from database.appdb.models import (
            Model as TModel,
            Field,
            Choice,
            Database as TDatabase,
        )
        from database.constructor.models import Group

        # To check select_related
        # test = await Group.objects.select_related(
        #     "logic.field.model.database"
        # ).find_one({"id": {"filter": "exact", "value": 1}})

        # To check date-base action
        # test = await TModel.objects.find(
        #     {
        #         "created_at": {
        #             "filter": "date",
        #             "value": "2024-10-14",
        #         }
        #     }
        # )

        # To check data-range
        # test = await TModel.objects.find(
        #     {
        #         "created_at": {
        #             "filter": "date_range",
        #             "start_date": "2024-10-15",
        #             "end_date": "2024-10-15",
        #         }
        #     }
        # )

        # To check ignore
        # test = await TDatabase.objects.ignore("name", "host")

        # To check filter with multiple values
        test = await TModel.objects.find(
            [
                {"database_id": {"filter": "exact", "value": 1}},
                {"name": {"filter": "exact", "value": "student"}},
            ]
        ).delete()

        # print("Check middleware data in request: ")
        # print(self.request.__dict__)

        # test = await Choice.objects.only("name", "label")

        return web.json_response(await test.__json__)

    # async def post(self):
    #     from database.appdb.models import Choice

    #     serializer = await DVGenerator(Choice).generate()
    #     payload = serializer(**await self._content)
    #     await payload.validate(table=Choice)
    #     if payload.errors:
    #         return web.json_response({"error": payload.errors}, status=422)

    #     res = await Choice.objects.insert(**payload.validated_data)
    #     return web.json_response(await res.__json__)
"""

import asyncio
from aiohttp import web
from database.appdb.models import Model as TModel
from database.appdb.connector import basedb

session = None


async def get_session():
    global session
    if session is None:
        session = basedb.session()
    return session


class TestApi(ApiView):
    async def get(self):
        try:
            session = await get_session()
            async with session.begin():
                obj, created = await TModel.objects.select_for_update().get_or_create(
                    id={"filter": "exact", "value": 19},
                    defaults={"name": "Userxyz", "database_id": 3},
                )
                # await asyncio.sleep(15)

                if created:
                    print(f"New entry created with id: {obj.id}")
                else:
                    print(f"Entry fetched with id: {obj.id}")

            return web.json_response(await obj.__json__)

        except Exception as e:
            print(f"Error occurred: {str(e)}")
            return web.json_response({"error": str(e)}, status=500)

    async def post(self):
        from database.appdb.models import ChoiceValue

        serializer = await DVGenerator(ChoiceValue).generate()
        payload = serializer(**await self._content)
        await payload.validate(table=ChoiceValue)
        if payload.errors:
            return web.json_response({"error": payload.errors}, status=422)

        res = await ChoiceValue.objects.insert(**payload.validated_data)
        return web.json_response(await res.__json__)


"""
class UpdateApi(ApiView):
    async def get(self):
        try:
            session = await get_session()  
            async with session.begin():  
                query = TModel.objects.select_for_update()  
                
                obj = await query.create_or_update(
                    id={"filter": "exact", "value": 19},
                    defaults={"name": "student", "database_id": 3}
                )
                print(f"Entry with id: {obj.id} processed.")

            return web.json_response(await obj.__json__)
        except Exception as e:
            return web.json_response({"error": str(e)}, status=500)


class TestApi(ApiView):
    async def get(self):
        from database.appdb.models import (
            Model as TModel,
            Field,
            Choice,
            Database as TDatabase,
        )

        query_conditions = [
            {"database_id": {"filter": "exact", "value": 1}},
            {"name": {"filter": "exact", "value": "TestUser"}},
        ]
        
        update_conditions = [
            {"status": {"filter": "exact", "value": "superadmin"}}  
        ]
        
        # Execute bulk update with additional conditions
        test = await TModel.objects.find(query_conditions).bulk_update(conditions=update_conditions, age="18")

        print("TEST", test)

        response_data = {
            "updated": test,
        }
        return web.json_response(response_data)

        from database.appdb.models import (
            Model as TModel,
            Field,
            Choice,
            Database as TDatabase,
        )
        from database.constructor.models import Group

        # Test NULL filter
        null_test = await Field.objects.find(
            {
                "suffix": {"filter": "null"}  
            }
        )

        # Test NOT NULL filter
        not_null_test = await Field.objects.find(
            {
                "suffix": {"filter": "not_null"}  
            }
        )

        # Test IN filter
        in_test = await TModel.objects.find(
            {
                "id": {"filter": "in", "value": ["1", "3"]} 
            }
        )

        # Example of combining all tests into a single response
        response_data = {
            "null_test": await null_test.__json__,
            "not_null_test": await not_null_test.__json__,
            "in_test": await in_test.__json__,
        }

        return web.json_response(response_data)'''
"""
