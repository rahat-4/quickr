from database.constructor.handler import Handler
from database.constructor.builder import QueryBuilderManager
from database.constructor.models import (
    Logic,
    Group,
    QueryBuilder,
    QueryStep,
    GroupLogic,
    GroupGroup,
)
from request.api.views import ApiView
from aiohttp import web
from database.appdb.models import Model
from database.table import Table
from core.dv.generator import DVGenerator
from utils.exceptions.validation import ValidationError
from aiohttp.web_exceptions import HTTPNotFound, HTTPBadRequest
from database.appdb.connector import basedb
from database.constructor.formater import format_data

handler = Handler()


class ConstructorView(ApiView):

    async def get_model(self, model_name):
        if not model_name:
            raise HTTPBadRequest(text="Model not provided.")
        elif model_name.lower() in ["database"]:
            raise HTTPNotFound(text="Model not found.")
        model = Table._get_table(model_name)
        return model

    async def get(self):
        func = self.request.match_info.get("model")
        id = self.request.query.get("id")
        try:
            # Convert id to an integer if it’s a string
            _id = int(id) if isinstance(id, str) else id
        except ValueError:
            return {"error": "Invalid group ID"}

        method = getattr(handler, f"get_{func}", None)

        if method:
            if method.__name__ in ["get_group", "get_group_logic"]:
                return web.json_response(await format_data(await method(_id)))
            return web.json_response(await method(_id))
        else:
            return web.json_response({"error": "Invalid function"})

    async def post(self):

        model_name = self.request.match_info.get("model")
        method = getattr(handler, f"create_{model_name}", None)
        data = await self._content

        serializer = DVGenerator(model := await self.get_model(model_name))
        serializer_class = await serializer.generate()

        if model_name == "group_logic":
            errors = {}  # Initialize the correct 'errors' variable

            logic_ids = data.get("logic_id")
            group_id = data.get("group_id")

            if not logic_ids or not group_id:
                return web.json_response(
                    {"error": "Logic ID and Group ID is required."}, status=422
                )

            # Validate group_id
            if group_id := data.get("group_id"):
                group = await Group.objects.find_one(
                    {"id": {"filter": "exact", "value": group_id}}
                )
                if not group:
                    errors[f"goruop_{group_id}"] = ["Invalid Id."]

            # Validate each logic_id in the logic_id list
            for logic_id in data["logic_id"]:
                logic = await Logic.objects.find_one(
                    {"id": {"filter": "exact", "value": logic_id}}
                )
                if not logic:
                    errors[f"Logic_{logic_id}"] = ["Invalid Id."]

            # If there are errors, return a response with status 422
            if errors:
                return web.json_response({"error": errors}, status=422)

            async with basedb.engine().begin() as conn:
                for logic_id in data["logic_id"]:
                    payload = {"group_id": data["group_id"], "logic_id": logic_id}

                    # Initialize the serializer with the new payload
                    serializer = serializer_class(**payload)

                    # Validate the serializer
                    await serializer.validate(table=Group)
                    if serializer.errors:
                        return web.json_response(
                            {"error": serializer.errors}, status=422
                        )
                    data = serializer.validated_data
                    if method:
                        insert = await method(data)

                if insert:
                    # delete_exclude_group_logic_id
                    exclude_group_logic = await GroupLogic.objects.find(
                        {
                            "group_id": {"filter": "exact", "value": group_id},
                        }
                    ).exclude({"logic_id": {"filter": "in", "value": logic_ids}})
                    if exclude_group_logic:
                        async for bul in exclude_group_logic:
                            _delete = await GroupLogic.objects.delete(bul.id)
                return web.json_response({"message": "Logic added successfully"})

        elif model_name == "group_group":
            errors = {}  # Initialize the correct 'errors' variable

            parent_group_id = data.get("parent_group_id")
            child_group_ids = data.get("child_group_id")

            if not parent_group_id or not child_group_ids:
                return web.json_response(
                    {"error": ["Parent Group ID and Child Group ID is required."]},
                    status=422,
                )

            if parent_group_id in child_group_ids:
                return web.json_response(
                    {"error": "Parent Group and Child Group can't be same."},
                    status=422,
                )

            # Validate group_id
            if parent_group_id := data.get("parent_group_id"):
                group = await Group.objects.find_one(
                    {"id": {"filter": "exact", "value": parent_group_id}}
                )
                if not group:
                    errors[f"goruop_{parent_group_id}"] = ["Invalid Id."]

            # Validate each logic_id in the logic_id list
            for child_group_id in data["child_group_id"]:
                group = await Group.objects.find_one(
                    {"id": {"filter": "exact", "value": child_group_id}}
                )
                if not group:
                    errors[f"goruop_{child_group_id}"] = ["Invalid Id."]

            # If there are errors, return a response with status 422
            if errors:
                return web.json_response({"error": errors}, status=422)

            async with basedb.engine().begin() as conn:
                for child_group_id in data["child_group_id"]:
                    payload = {
                        "parent_group_id": data["parent_group_id"],
                        "child_group_id": child_group_id,
                    }

                    # Initialize the serializer with the new payload
                    serializer = serializer_class(**payload)

                    # Validate the serializer
                    await serializer.validate(table=Group)
                    if serializer.errors:
                        return web.json_response(
                            {"error": serializer.errors}, status=422
                        )
                    data = serializer.validated_data
                    if method:
                        insert = await method(data)

                if insert:
                    # delete_exclude_group_logic_id
                    exclude_group_group = await GroupGroup.objects.find(
                        {
                            "parent_group_id": {
                                "filter": "exact",
                                "value": parent_group_id,
                            },
                        }
                    ).exclude(
                        {"child_group_id": {"filter": "in", "value": child_group_ids}}
                    )
                    if exclude_group_group:
                        async for bul in exclude_group_group:
                            _delete = await GroupGroup.objects.delete(bul.id)
                return web.json_response({"message": "Group Group added successfully"})

        else:
            payload = serializer_class(**data)
            await payload.validate(table=model)
            if payload.errors:
                return web.json_response({"error": payload.errors}, status=422)
            data = payload.validated_data
            if method:
                insert = await method(data)
                return web.json_response(insert)

    async def put(self):
        model_name = self.request.match_info.get("model")
        id = self.request.query.get("id", None)

        data = await self._content
        try:
            _id = int(id) if isinstance(id, str) else id
        except ValueError:
            return {"error": "Invalid group ID"}

        if id is None:
            return web.json_response({"error": "id is required in query."}, status=400)

        method = getattr(handler, f"update_{model_name}", None)

        serializer = DVGenerator(model := await self.get_model(model_name))
        serializer_class = await serializer.generate()
        payload = serializer_class(**data)
        await payload.validate(table=model)
        if payload.errors:
            return web.json_response({"error": payload.errors}, status=422)
        data = payload.validated_data
        if method:
            update = await method(_id, data)
            return web.json_response(update)


class QueryBuilderView(ApiView):

    async def get_builder_id(self):
        builder_id = int(self.request.query.get("id")) or web.json_response(
            {"error": "id is required in query."}, status=400
        )
        return builder_id

    async def get(self):
        builder_id = await self.get_builder_id()
        if isinstance(builder_id, web.Response):
            return builder_id
            """ 
            query builder
            """

        # builder = await QueryBuilder.objects.select_related(
        #     "QueryBuilder.steps.filtering.logic.field.model",
        #     "QueryBuilder.steps.model",
        # ).find_one({"id": {"filter": "exact", "value": builder_id}})

        builder = await Model.objects.find_one(
            {"id": {"filter": "exact", "value": builder_id}}
        ).delete()

        if not builder:
            return web.json_response({"error": "Builder not found."}, status=404)

        return web.json_response("ok")
        manager = QueryBuilderManager(builder)
        execute = await manager.execute_all_steps()
        # execute = await manager.reset()

        if not execute:
            return web.json_response({"error": "Builder execution failed."}, status=500)

        return web.json_response(execute)

        return web.json_response(await builder.__json__)
