import logging
from functools import wraps
from aiohttp import web


class Memoize:
    def __init__(self, in_memory=True, in_redis=False):
        self.in_memory = in_memory
        self.in_redis = in_redis
        self.static_cache = {}

    def get_from_memory(self, key):
        print(f"Retrieving from cache with key: {key}")
        return self.static_cache.get(key)

    def set_in_memory(self, key, value):
        print(f"Setting cache with key: {key} and value: {value}")
        self.static_cache[key] = value

    def static(self):
        def decorator(func):
            @wraps(func)
            async def wrapped(*args, **kwargs):
                # Create a cache key based on the function name and the arguments
                func_key = (func.__name__,)

                # Handle positional arguments (e.g., a request object)
                for arg in args:
                    if isinstance(arg, dict):
                        func_key += (frozenset(arg.items()),)
                    elif hasattr(arg, "path") and hasattr(arg, "method"):
                        func_key += (arg.method, arg.path)
                    else:
                        func_key += (arg,)

                # Handle keyword arguments
                func_key += tuple((k, v) for k, v in kwargs.items())

                # Check cache
                cached_result = self.get_from_memory(func_key)
                if cached_result is not None:
                    print(f"Cache hit: {cached_result}")
                    # Return the cached response directly
                    print(type(cached_result))
                    return cached_result

                # Call the original function if result is not cached
                print("Cache miss: Calling the original function")
                result = await func(*args, **kwargs)

                # Store the result in cache
                self.set_in_memory(func_key, result)
                return result

            return wrapped

        return decorator
