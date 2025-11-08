from utils.router import Path
from aiohttp import web
from .manager import generate_openapi_spec


async def serve_openapi_json(request):
    schema = await generate_openapi_spec(request.app)
    return web.json_response(schema)


async def serve_swagger_ui(request):
    return web.FileResponse("request/api/openapi/swagger.html")


urls = [
    Path("/openapi.json", serve_openapi_json),
    Path("/swagger", serve_swagger_ui),
]
