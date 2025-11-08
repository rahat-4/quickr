"""
Title: Add CRUD Websocket routes
Author: Md Imran Hossain
Datetime: 01-10-2024 12:12 PM
dependencies: 
"""

from aiohttp import web
from aiohttp.web_exceptions import HTTPNotFound, HTTPBadRequest
import aiohttp

from database.table import Table
from core.dv import Model
from core.dv import fields

from database.table import Table
from core.dv.generator import DVGenerator


class BodyWithPayload(Model):
    method = fields.String()
    payload = fields.Json()
    query = fields.Json(nullable=True)


class BodyWithoutPayload(Model):
    method = fields.String()
    query = fields.Json(nullable=True)


class WSView(web.View):
    key = "id"

    async def get_method(self, data):
        method = data.get("method")
        if not method:
            await self.error_response(
                self.ws, message={"error": {"method": ["This field is required."]}}
            )
        else:
            if not hasattr(self, f"event_{method.lower()}"):
                available_methods = [
                    method.replace("event_", "")
                    for method in dir(self)
                    if method.startswith("event_")
                ]
                await self.error_response(
                    self.ws,
                    message={
                        "error": {
                            "method": [
                                f"Value must be one of the following: {', '.join(available_methods)}."
                            ]
                        }
                    },
                )
        return method

    async def handler(self, ws) -> dict:
        async for msg in ws:
            data = msg.json()
            method = await self.get_method(data)
            handler = getattr(self, f"event_{method.lower()}", None)
            if handler:
                await handler(ws, data)

    async def _method_is_available(self, data):
        key = data.get("query", {}).get(self.key, None)
        if key is None:
            await self.error_response(
                self.ws, message={"error": f"{self.key} is required in query."}
            )
        return key

    async def get_model(self):
        exclude_models = ["database"]
        model_name = self.request.match_info.get("model", None)
        if not model_name:
            await self.ws.close(
                code=aiohttp.WSCloseCode.TRY_AGAIN_LATER, message="Model not provided."
            )
        elif model_name.lower() in exclude_models:
            await self.ws.close(
                code=aiohttp.WSCloseCode.TRY_AGAIN_LATER, message="Model not found."
            )
        model = Table._get_table(model_name)
        if not model:
            await self.ws.close(
                code=aiohttp.WSCloseCode.TRY_AGAIN_LATER, message="Model not found."
            )
        return model

    async def get(self):
        ws = web.WebSocketResponse()
        await ws.prepare(self.request)
        self.ws = ws
        try:
            model = await self.get_model()
            await self.handler(ws)
        finally:
            await ws.close()  # Close the WebSocket on exit
        return ws

    async def event_get(self, ws, data):
        body = BodyWithoutPayload(**data)
        await body.validate()
        if body.errors:
            await self.error_response(ws, message=body.errors)
        else:
            model = await self.get_model()
            id = data.get("query", {}).get("id", None)
            if id:
                data = await model.objects.find_one(
                    {"id": {"filter": "exact", "value": id}}
                )
                if not data:
                    await self.error_response(ws, message="Record not found.")
                    return
            else:
                data = await model.objects.find()
            await ws.send_json(await data.__json__)

    async def event_post(self, ws, data):
        body = BodyWithPayload(**data)
        await body.validate()
        if body.errors:
            await self.error_response(ws, message=body.errors)
        else:
            serializer = DVGenerator(model := await self.get_model())
            serializer_class = await serializer.generate()
            payload = serializer_class(**body.validated_data.get("payload"))

            await payload.validate(table=model)
            if payload.errors:
                # raise ValidationError(errors)
                await self.error_response(ws, message=payload.errors)
                return
            created = await model.objects.insert(**payload.validated_data)
            await ws.send_json(await created.__json__)

    async def event_put(self, ws, data):
        body = BodyWithPayload(**data)
        await body.validate()
        if body.errors:
            await self.error_response(ws, message=body.errors)
        else:
            key = await self._method_is_available(body.validated_data)
            if key is None:
                return
            _payload = body.validated_data.get("payload")
            serializer = DVGenerator(model := await self.get_model())
            serializer_class = await serializer.generate()
            payload = serializer_class(**_payload)
            instance = await self.get_object(key)
            if instance is None:
                await self.error_response(ws, message="Record not found.")
                return
            await payload.validate(partial=True, table=model, instance=instance)
            if payload.errors:
                # raise ValidationError(errors)
                await self.error_response(ws, message=payload.errors)
                return
            if not payload.validated_data:
                await self.error_response(ws, message="Nothing to update.")
                return
            updated = await model.objects.update(instance.id, **payload.validated_data)
            await ws.send_json(await updated.__json__)

    async def event_delete(self, ws, data):
        body = BodyWithoutPayload(**data)
        await body.validate()
        if body.errors:
            await self.error_response(ws, message=body.errors)
        else:
            key = await self._method_is_available(body.validated_data)
            if key is None:
                return
            instance = await self.get_object(key_value=key)
            if instance is None:
                await self.error_response(ws, message="Record not found.")
                return
            model = await self.get_model()
            delete = await model.objects.delete(id=instance.id)
            await ws.send_json({})

    async def error_response(self, ws, message=None):
        if message:
            if isinstance(message, dict):
                await ws.send_json(message)
            else:
                await ws.send_str(message)
        else:
            await ws.send_json({"error": "Unsupported data."})

    async def get_object(self, key_value=None):
        model = await self.get_model()
        if key_value:
            data = await model.objects.find_one(
                {self.key: {"filter": "exact", "value": key_value}}
            )
        else:
            data = await model.objects.find()
        return data
