import re
from typing import Dict, Any, Callable
import socketio


class DynamicNamespace(socketio.Namespace):
    def __init__(self, namespace=None):
        super().__init__(namespace)
        self.event_routes: Dict[str, Dict[str, Tuple[re.Pattern, Callable]]] = {}

    def on(self, event, handler):
        if event not in self.event_routes:
            self.event_routes[event] = {}

        # Convert event to regex pattern
        pattern = "^" + re.sub(r"<(\w+)>", r"(?P<\1>[^/]+)", event) + "$"
        self.event_routes[event][event] = (re.compile(pattern), handler)

        # Register a catch-all handler for this event
        super().on(event, self.dispatch_event)

    def dispatch_event(self, *args, **kwargs):
        event = self.event
        sid = kwargs.get("sid", None)

        for route_event, (pattern, handler) in self.event_routes[event].items():
            match = pattern.match(event)
            if match:
                params = match.groupdict()
                return handler(self, sid, *args, **params, **kwargs)

        raise ValueError(f"No handler found for event {event}")


# Example usage
sio = socketio.Server()

# Create a dynamic namespace
dynamic_nsp = DynamicNamespace("/dynamic")


@dynamic_nsp.on("connect")
def connect(nsp, sid):
    print(f"Client connected: {sid}")


@dynamic_nsp.on("message/<room>")
def message_room(nsp, sid, room, data):
    print(f"Received message in room {room} from {sid}: {data}")
    nsp.emit("response", f"Message received in room {room}", room=room)


@dynamic_nsp.on("join/<room>")
def join_room(nsp, sid, room):
    nsp.enter_room(sid, room)
    print(f"Client {sid} joined room {room}")
    nsp.emit("response", f"Joined room {room}", room=room)


# Register the namespace with the server
sio.register_namespace(dynamic_nsp)

# Set up a simple WSGI app (you'd typically use a full-fledged web framework here)
app = socketio.WSGIApp(sio)

if __name__ == "__main__":
    import eventlet

    eventlet.wsgi.server(eventlet.listen(("", 8000)), app)
