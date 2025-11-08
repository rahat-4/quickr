from utils.aiosocketio.main import sio
from utils.logger import logger
import socketio


class SIOView(socketio.AsyncNamespace):

    async def on_get(self, sid, data, *args, **kwargs):
        """Handle incoming messages in default namespace."""
        logger.info(f"GET: Received message from {sid}: {data}")
        return {"message": "Message received"}

    async def on_post(self, sid, data, args):
        """Handle incoming messages in default namespace."""
        logger.info(f"POST: Received message from {sid}: {args} : {data}")
        await sio.emit(
            "response", {"message": "Message received"}, room=sid, namespace="/"
        )

    async def on_put(self, sid, data, model):
        """Handle incoming messages in default namespace."""
        logger.info(f"PUT: Received message from {sid}: {data}")
        await sio.emit(
            "response", {"message": "Message received"}, room=sid, namespace="/"
        )

    async def on_delete(self, sid, data, *args, **kwargs):
        """Handle incoming messages in default namespace."""
        logger.info(f"DELETE: Received message from {sid}: {data}")
        await sio.emit(
            "response", {"message": "Message received"}, room=sid, namespace="/"
        )


sio.register_namespace(SIOView("/crud/{model}"))
