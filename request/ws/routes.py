from utils.router import Path, Group
from .views import *
from .wsview import WSView


urls = [
    Path("/ws/crud/{model}", WSView),
]
