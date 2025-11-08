from .api.routes import urls as api_urls
from .ws.routes import urls as ws_urls

from .socketio.views import *

urls = api_urls + ws_urls
