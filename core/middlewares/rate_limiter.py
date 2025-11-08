# import aioredis
import redis.asyncio as aioredis
from functools import wraps
from aiohttp import web
import re
from datetime import datetime, timedelta


class RedisHandler:
    def __init__(self, uri):
        self.uri = uri
        self._client = None

    @property
    async def client(self):
        if self._client is None:
            await self.connect()
        return self._client

    async def connect(self):
        self._client = await aioredis.from_url(self.uri)

    async def get(self, key):
        client = await self.client
        data = await client.get(key)
        if data is None:
            return None
        return int(data.decode("utf-8"))

    async def set(self, key, value, period=60):
        client = await self.client
        return await client.set(key, value, ex=period)

    async def incr(self, key):
        client = await self.client
        return await client.incr(key)


class RateLimiter:

    def __init__(self, storage_uri, use_remote_addr=True):
        self.use_remote_addr = use_remote_addr

        redis = re.match(r"redis://(.*?):(\d+)", storage_uri)
        if redis:
            self.client = RedisHandler(storage_uri)
        else:
            raise ValueError("Invalid storage URI")

    def limit(self, limit, period):
        def decorator(f):
            @wraps(f)
            async def wrapped(request):
                addr = request.request.remote
                addr = f"ratelimit:{addr}/{period}/{limit}{request.request.path}"
                current = await self.client.get(addr)
                if current is None:
                    await self.client.set(addr, 1, period=period)
                    return await f(request)
                if current < limit:
                    await self.client.incr(addr)
                    return await f(request)
                else:
                    return web.json_response(
                        {"error": "Rate limit exceeded"}, status=429
                    )

            return wrapped

        return decorator

    def middleware(self, limit, period, prefix=None, ignore_prefix=None):
        @web.middleware
        async def limiter_middleware(request, handler):
            if ignore_prefix:
                if request.path.startswith(ignore_prefix):
                    return await handler(request)
            if prefix:
                if not request.path.startswith(prefix):
                    return await handler(request)
            addr = request.remote
            addr = f"ratelimit:{addr}/{period}/{limit}{request.path}"
            current = await self.client.get(addr)
            if current is None:
                await self.client.set(addr, 1, period=period)
                return await handler(request)
            if current < limit:
                await self.client.incr(addr)
                return await handler(request)
            else:
                return web.json_response({"error": "Rate limit exceeded"}, status=429)

        return limiter_middleware
