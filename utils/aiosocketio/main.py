import socketio
from utils.logger import logger
from aiohttp import web


# Redis message queue for scaling
mgr = socketio.AsyncRedisManager("redis://localhost:6379/0")


class Sio:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.server = socketio.AsyncServer(
                async_mode="aiohttp",
                client_manager=mgr,  # Enables horizontal scaling with Redis
                cors_allowed_origins="*",  # Set proper CORS rules
            )
            cls._instance.clients = {}  # Stores clients per namespace
        return cls._instance

    def register_namespace(self, namespace: str):
        """Register a new namespace with the SocketIO server."""
        self.server.register_namespace(namespace)

    async def attach(self, app: web.Application):
        """Attach the SocketIO server to the aiohttp application."""
        self.server.attach(app)
        self.server.on("connect", self.connect)
        self.server.on("disconnect", self.disconnect)

    def event(self, event, namespace=None):
        """Custom event decorator to register events to the server."""

        def decorator(func):
            if namespace:
                self.server.on(event, func, namespace=namespace)
            else:
                self.server.on(event, func)
            return func

        return decorator

    @classmethod
    def on(cls, event, namespace=None):
        """Event registration using the SocketIO `on` method for specific namespaces."""

        def decorator(func):
            cls._instance.server.on(event, func, namespace=namespace)
            return func

        return decorator

    async def connect(self, sid, environ, namespace="/"):
        """Handle new client connections with optional authentication."""
        token = environ.get("HTTP_AUTHORIZATION")  # Assume token is passed in headers
        if not await self.authenticate(token):
            logger.warning(
                f"Authentication failed for client {sid} in namespace {namespace}"
            )
            await self.server.disconnect(sid, namespace=namespace)
            return

        logger.info(f"Client {sid} connected to namespace {namespace}")
        if namespace not in self.clients:
            self.clients[namespace] = {}
        self.clients[namespace][sid] = {"environ": environ, "rooms": set()}

    async def authenticate(self, token: str) -> bool:
        """Authentication method (can be replaced with any token validation logic)."""
        return True
        if not token:
            return False
        # Placeholder logic, replace with actual token verification
        return token == "test"

    async def disconnect(self, sid, namespace):
        """Handle client disconnection from a specific namespace."""
        logger.info(f"Client {sid} disconnected from namespace {namespace}")
        if namespace in self.clients and sid in self.clients[namespace]:
            del self.clients[namespace][sid]

    async def emit(self, event, data, namespace=None, room=None, broadcast=False):
        """Emit events to specific clients, rooms, or broadcast to all within a namespace."""
        if broadcast:
            await self.server.emit(event, data, namespace=namespace, broadcast=True)
        elif room:
            await self.server.emit(event, data, namespace=namespace, room=room)
        else:
            for client in self.clients.get(namespace, {}):
                await self.server.emit(event, data, room=client, namespace=namespace)

    async def join_room(self, sid, room, namespace=None):
        """Let the client join a room within a specific namespace."""
        logger.info(f"Client {sid} joining room {room} in namespace {namespace}")
        self.clients[namespace][sid]["rooms"].add(room)
        await self.server.enter_room(sid, room, namespace=namespace)

    async def leave_room(self, sid, room, namespace=None):
        """Let the client leave a room within a specific namespace."""
        logger.info(f"Client {sid} leaving room {room} in namespace {namespace}")
        if room in self.clients[namespace][sid]["rooms"]:
            self.clients[namespace][sid]["rooms"].remove(room)
        await self.server.leave_room(sid, room, namespace=namespace)

    @classmethod
    def middleware(cls, func):
        """Custom middleware for SocketIO events."""
        cls._instance.server.middleware(func)


# Instantiate the singleton instance
sio = Sio()
