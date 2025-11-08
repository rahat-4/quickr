from ..restapi import ApiView
from aiohttp import web
from database.appdb.models import Endpoint, Field, ApiParam
from .generator import PayloadGenerator
from database.appdb.enums import MethodType


class IncomingView(ApiView):

    async def __details(self):
        path = "/" + self.request.match_info.get("tail")
        method = self.request.method
        endpoint = await Endpoint.objects.find_one(
            {
                "path": {"filter": "exact", "value": path},
                "method": {"filter": "exact", "value": method},
            }
        )
        if not endpoint:
            raise web.HTTPNotFound()
        self.endpoint = endpoint
        params = await ApiParam.objects.find(
            {"api_id": {"filter": "exact", "value": endpoint.id}}
        )
        self.params = params
        if not endpoint:
            raise web.HTTPNotFound()
        if method.lower() in ["post", "put"]:
            payload = endpoint.payload
            self.payload = payload
            fields = await Field.objects.find(
                {"model_id": {"filter": "exact", "value": payload.id}}
            )
            self.fields = fields

    async def __check_params(self):
        errors = {
            "query": {},
            "headers": {},
        }
        params = {
            "query": {},
            "headers": {},
        }
        async for param in self.params:
            if param.location.value.lower() == "query":
                if param.name not in self.request.query and param.required:
                    errors["query"][param.name] = f"This field is required."
                elif param.name in self.request.query:
                    value = self.request.query[param.name]
                    if param.value_type.value.lower() == "integer":
                        if not value.isnumeric():
                            errors["query"][
                                param.name
                            ] = f"{param.name} must be an integer."
                        else:
                            params["query"][param.name] = int(value)
                    elif param.value_type.value.lower() == "float":
                        if not value.replace(".", "", 1).isnumeric():
                            errors["query"][
                                param.name
                            ] = f"{param.name} must be a float."
                        else:
                            params["query"][param.name] = float(value)
                    elif param.value_type.value.lower() == "text":
                        if not isinstance(value, str):
                            errors["query"][
                                param.name
                            ] = f"{param.name} must be a string."
                        else:
                            params["query"][param.name] = value
                    elif param.value_type.value.lower() == "boolean":
                        if value.lower() != "true" and value.lower() != "false":
                            errors["query"][
                                param.name
                            ] = f"{param.name} must be a boolean."
                        else:
                            params["query"][param.name] = value == "true"
                else:
                    params["query"][param.name] = None

            if param.location.value.lower() == "headers":
                if param.name not in self.request.headers and param.required:
                    errors["headers"][param.name] = f"This field is required."
                elif param.name in self.request.headers:
                    value = self.request.headers[param.name]
                    if param.value_type.value.lower() == "integer":
                        if not value.isnumeric():
                            errors["headers"][
                                param.name
                            ] = f"{param.name} must be an integer."
                        else:
                            params["headers"][param.name] = int(value)
                    elif param.value_type.value.lower() == "float":
                        if not value.replace(".", "", 1).isnumeric():
                            errors["headers"][
                                param.name
                            ] = f"{param.name} must be a float."
                        else:
                            params["headers"][param.name] = float(value)
                    elif param.value_type.value.lower() == "text":
                        if not isinstance(value, str):
                            errors["headers"][
                                param.name
                            ] = f"{param.name} must be a string."
                        else:
                            params["headers"][param.name] = value
                    elif param.value_type.value.lower() == "boolean":
                        if value.lower() != "true" and value.lower() != "false":
                            errors["headers"][
                                param.name
                            ] = f"{param.name} must be a boolean."
                        else:
                            params["headers"][param.name] = value.lower() == "true"
                else:
                    params["headers"][param.name] = None
        error = {}
        if errors["query"]:
            error["query"] = errors["query"]
        if errors["headers"]:
            error["headers"] = errors["headers"]
        return params, error

    async def __serializer(self):
        data = await self._content
        if self.payload:
            serializer = await PayloadGenerator(self.payload, self.fields).generate()
            return serializer

    async def get(self, *args, **kwargs):
        await self.__details()
        params, errors = await self.__check_params()
        if errors:
            return web.json_response({"error": errors}, status=422)
        return web.json_response(params)

    async def post(self, *args, **kwargs):
        await self.__details()
        params, errors = await self.__check_params()
        if errors:
            return web.json_response({"error": errors}, status=422)
        serializer = await self.__serializer()
        data = await self._content
        payload = serializer(**data)
        await payload.validate()
        if payload.errors:
            return web.json_response({"error": payload.errors}, status=422)
        body = {
            "query": params["query"],
            "headers": params["headers"],
            "payload": payload.validated_data,
        }
        return web.json_response(body)

    async def put(self, *args, **kwargs):
        await self.__details()
        params, errors = await self.__check_params()
        if errors:
            return web.json_response({"error": errors}, status=422)
        serializer = await self.__serializer()
        data = await self._content
        payload = serializer(**data)
        await payload.validate()
        if payload.errors:
            return web.json_response({"error": payload.errors}, status=422)
        body = {
            "query": params["query"],
            "headers": params["headers"],
            "payload": payload.validated_data,
        }
        return web.json_response(body)

    async def delete(self, *args, **kwargs):
        await self.__details()
        params, errors = await self.__check_params()
        if errors:
            return web.json_response({"error": errors}, status=422)
        return web.json_response(params)
