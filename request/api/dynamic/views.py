"""
Title: Add CRUD routes
Author: Md Imran Hossain
Datetime: 029-09-2024 9:11 AM
dependencies: 
"""

from ..restapi import ApiView
from utils.exceptions.validation import ValidationError
from aiohttp import web
from aiohttp.web_exceptions import HTTPNotFound, HTTPBadRequest

from database.table import Table
from core.dv.generator import DVGenerator

from database.appdb.models import Model


class AppModelView(ApiView):
    key = "id"

    async def get_model(self):
        exclude_models = ["database"]
        model_name = self.request.match_info.get("model", None)
        if not model_name:
            raise HTTPBadRequest(text="Model not provided.")
        elif model_name.lower() in exclude_models:
            raise HTTPNotFound(text="Model not found.")
        model = Table._get_table(model_name)
        return model

    async def get(self, *args, **kwargs):
        model_name = self.request.match_info.get("model", None)
        if not model_name:
            return web.json_response({"models": Table._get_table()}, status=400)
        elif model_name == "_all":
            return web.json_response(
                {
                    "models": [
                        table
                        for table in Table._get_table()
                        if table.lower() != "database"
                    ]
                },
                status=200,
            )
        model = Table._get_table(model_name)
        if model:
            id = self.request.query.get("id", None)
            depth = int(self.request.query.get("depth", 0))
            if id:
                if depth:
                    query = model.objects.join_depth(depth).find_one(
                        {"id": {"filter": "exact", "value": id}}
                    )
                else:
                    query = model.objects.find_one(
                        {"id": {"filter": "exact", "value": id}}
                    )
                data = await query
                if data:
                    return web.json_response(await data.__json__)
                return web.json_response({"error": "Record not found."}, status=404)
            query = model.objects.find()
            if depth:
                query = query.join_depth(depth)
            data = await query
            return web.json_response(await data.__json__)
        return web.json_response({"error": "Model not found."}, status=404)

    async def _method_is_available(self):
        key = self.request.query.get(self.key)
        if not key:
            # return web.json_response(
            #     {"error": f"{self.key} is required in query."}, status=400
            # )
            raise web.HTTPBadRequest(text=f"{self.key} is required in query.")

    async def post(self, *args, **kwargs):
        _payload = await self._content
        serializer = DVGenerator(model := await self.get_model())

        serializer_class = await serializer.generate()
        payload = serializer_class(**_payload)

        await payload.validate(table=model)
        if payload.errors:
            # raise ValidationError(errors)
            return web.json_response({"error": payload.errors}, status=422)
        created = await model.objects.insert(**payload.validated_data)
        return web.json_response(await created.__json__)
        # return web.json_response(payload.validated_data)

    async def put(self, *args, **kwargs):
        await self._method_is_available()
        _payload = await self._content
        serializer = DVGenerator(model := await self.get_model())
        serializer_class = await serializer.generate()
        payload = serializer_class(**_payload)
        instance = await self.get_object()
        if instance is None:
            return web.json_response({"error": "Record not found."}, status=404)
        await payload.validate(
            partial=True, table=model, instance=await self.get_object()
        )
        if payload.errors:
            # raise ValidationError(errors)
            return web.json_response({"error": payload.errors}, status=422)
        if not payload.validated_data:
            return web.json_response({"error": "Nothing to update."}, status=422)
        updated = await model.objects.update(instance.id, **payload.validated_data)
        return web.json_response(await updated.__json__)

    # async def options(self, *args, **kwargs):
    #     return web.json_response({}, status=200)

    async def delete(self, *args, **kwargs):
        await self._method_is_available()
        instance = await self.get_object()
        if instance is None:
            return web.json_response({"error": "Record not found."}, status=404)
        model = await self.get_model()
        delete = await model.objects.find(
            {"id": {"filter": "exact", "value": instance.id}}
        ).delete()
        return web.json_response({"total_deleted": delete}, status=204)

    async def get_object(self):
        model = await self.get_model()
        if model is None:
            raise HTTPBadRequest
        key = self.request.query.get(self.key)
        if key:
            data = await model.objects.find_one(
                {"id": {"filter": "exact", "value": key}}
            )
        else:
            data = await model.objects.find()
        return data
