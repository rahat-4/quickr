import socketio
import functools


class Sio:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.server = socketio.AsyncServer()
            cls._instance.clients = set()
        return cls._instance

    async def attach(self, app):
        self.server.attach(app)
        self.server.on("connect", self.connect)
        self.server.on("ping", self.pong)
        self.server.on("disconnect", self.disconnect)

    def event(self, event):
        def decorator(func):
            setattr(self, event, func)
            return func

        return decorator

    @classmethod
    def on(cls, event):
        def decorator(func):
            cls._instance.server.on(event, func)

        return decorator

    async def connect(self, sid, environ):
        self.clients.add(sid)

    async def emit(self, event, data):
        for client in self.clients:
            await self.server.emit(event, data, room=client)

    async def pong(self, sid, data):
        await self.emit("ping", "pong")

    async def disconnect(self, sid):
        self.clients.remove(sid)


sio = Sio()
