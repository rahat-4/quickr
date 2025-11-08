from aiohttp import web
from aiohttp.web_exceptions import HTTPNotFound, HTTPBadRequest
import xml.etree.ElementTree as ET


class ApiView(web.View):

    @property
    async def _content(self) -> dict:
        """
        Returns the payload data of the request
        """
        content_type = self.request.content_type
        try:
            match content_type:
                case "application/json":
                    data = await self.request.json()

                case "application/x-www-form-urlencoded" | "multipart/form-data":
                    data = dict(await self.request.post())

                case "application/xml":
                    xml_string = await self.request.text()
                    data = self._parse_xml(xml_string)

                case "text/plain":
                    text = await self.request.text()
                    data = self._parse_text(text)

                case _:
                    raise HTTPBadRequest(text="Unsupported Media Type")

        except HTTPBadRequest:
            raise HTTPBadRequest(text="Unsupported Media Type")
        except Exception as e:
            raise HTTPBadRequest(text=f"Invalid data: {str(e)}")

        return data

    def _parse_xml(self, xml_string: str) -> dict:
        """
        Parse XML string into a dictionary.
        """
        try:
            root = ET.fromstring(xml_string)
            data = {}
            for child in root:
                # data[child.tag] = child.text.strip() if child.text else None
                for subchild in child:
                    data[subchild.tag] = (
                        subchild.text.strip() if subchild.text else None
                    )

            return data
        except ET.ParseError:
            raise HTTPBadRequest(text="Invalid XML format")

    def _parse_text(self, text: str) -> dict:
        """
        Parse text/plain into a dictionary.
        """
        data = {}
        for line in text.split("|"):
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()
        return data

    async def get(self, *args, **kwargs):
        raise web.HTTPMethodNotAllowed("GET", allowed_methods=["GET"])

    async def post(self, *args, **kwargs):
        raise web.HTTPMethodNotAllowed("POST", allowed_methods=["POST"])

    async def put(self, *args, **kwargs):
        raise web.HTTPMethodNotAllowed("PUT", allowed_methods=["PUT"])

    async def patch(self, *args, **kwargs):
        raise web.HTTPMethodNotAllowed("PATCH", allowed_methods=["PATCH"])

    async def delete(self, *args, **kwargs):
        raise web.HTTPMethodNotAllowed("DELETE", allowed_methods=["DELETE"])

    @classmethod
    def is_get_overridden(cls):
        return cls.get != ApiView.get

    @classmethod
    def is_post_overridden(cls):
        return cls.post != ApiView.post

    @classmethod
    def is_put_overridden(cls):
        return cls.put != ApiView.put

    @classmethod
    def is_delete_overridden(cls):
        return cls.delete != ApiView.delete
