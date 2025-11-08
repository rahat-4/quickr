from aiohttp import web


def isInternalAPI(prefix: str = None, ignore_prefix: str = None):
    @web.middleware
    async def middleware(request, handler):
        if ignore_prefix:
            if request.path.startswith(ignore_prefix):
                return await handler(request)
        if prefix:
            if not request.path.startswith(prefix):
                return await handler(request)
        secret = request.headers.get("X-Api-Key")
        if not secret:
            return web.json_response({"error": "Api key is missing"}, status=403)
        if secret != request.app["__secret__"]:
            return web.json_response({"error": "Api key is invalid"}, status=403)
        return await handler(request)

    return middleware
