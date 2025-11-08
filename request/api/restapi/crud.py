from .base import ApiView
from utils.exceptions.validation import ValidationError
from aiohttp import web
from aiohttp.web_exceptions import HTTPNotFound, HTTPBadRequest


class CrudView(ApiView):
    key = "_id"  # default key which is used to find a document
    schema = (
        None  # schema for validation of data, if None then its give an error on init
    )
    queryset = None  # queryset for the view to perform operations on the database

    def __init__(self, *args, **kwargs):
        if self.schema is None:
            raise NotImplementedError("Schema is not defined")
        super().__init__(*args, **kwargs)

    async def get(self, *args, **kwargs):
        instance = await self.get_object()
        if instance:
            return web.json_response(await instance.json(), status=200)
        raise HTTPNotFound()

    async def _method_is_available(self):
        key = self.request.match_info.get(self.key)
        if key is None:
            raise web.HTTPMethodNotAllowed("GET", allowed_methods=["GET"])

    async def post(self, *args, **kwargs):
        _payload = await self._content
        payload = self.schema()
        data, errors, warnings = await payload.validate()
        response = {"data": data}
        if errors:
            # raise ValidationError(errors)
            return web.json_response({"error": errors}, status=422)
        elif warnings:
            response["warning"] = warnings
        create = await payload.save()
        return web.json_response({"_id": str(create)}, status=201)

    async def put(self, *args, **kwargs):
        await self._method_is_available()
        instance = await self.get_object()
        data = await self._content
        update = await instance.update(**data)
        return web.json_response({"success": "Successfully updated."}, status=200)

    # async def options(self, *args, **kwargs):
    #     return web.json_response({}, status=200)

    async def delete(self, *args, **kwargs):
        await self._method_is_available()
        instance = await self.get_object()
        await instance.delete()
        return web.json_response({}, status=204)

    async def get_object(self):
        if self.request.match_info.get(self.key) is not None:
            queryset = {self.key: self.request.match_info.get(self.key)}
            data = await self.schema.dbaction.find_one(**queryset)
            if not data:
                raise HTTPNotFound()
            return data
        data = await self.schema.dbaction.find()
        return data
