from aiohttp import web
import aiohttp
from aiohttp.web_exceptions import HTTPExpectationFailed, HTTPForbidden


def extract_headers_middleware():
    @web.middleware
    async def middleware(request, handler):
        host = request.headers.get("Host", "Unknown Host")
        user_agent = (
            request.headers.get("sec-ch-ua", "Unknown User-Agent Browser")
            if "sec-ch-ua" in request.headers
            else request.headers.get("User-Agent", "Unknown User-Agent")
        )
        platform = request.headers.get("sec-ch-ua-platform", "Unknown Platform")
        ip = request.remote
        domain = host.split(":")[0] if host else "Unknown Domain"

        request["host"] = host
        request["user_agent"] = user_agent
        request["platform"] = platform
        request["ip"] = ip
        request["domain"] = domain

        return await handler(request)

    return middleware
