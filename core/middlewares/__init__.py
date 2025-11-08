# from .rate_limiter import RateLimiter
from .cors import cors_middleware
from core.middlewares.rate_limiter import RateLimiter

from core.middlewares.authentication.internal import isInternalAPI
from core.middlewares.request.header_extract import extract_headers_middleware
from core.middlewares.request.request_log import request_log_middleware

# limiter = RateLimiter("redis://127.0.0.1:6379")

# middlewares = [limiter.middleware(limit=5, period=60), cors_middleware(allow_all=True)]

middlewares = [
    isInternalAPI(prefix="/cores"),
    extract_headers_middleware(),
    request_log_middleware(),
]
