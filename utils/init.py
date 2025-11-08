from aiohttp import web
from . import reloader
from datetime import datetime
import logging, time
import sys, os

# from routes import urls
from request.routes import urls
from .router import Router

# from src.database.migrations.track import track

from aiohttp.abc import AbstractAccessLogger
from .logger import logger, loading_animation


class AccessLogger(AbstractAccessLogger):
    def log(self, request, response, time):
        self.logger.info(
            f'* {datetime.now().strftime("[ %d/%m/%Y %H:%M:%S %p ]")} - {request.remote} - {request.method}:{request.path} -> {response.status}: {round(time, 2)}s'
        )


# class AccessLogger(AbstractAccessLogger):
#     def log(self, request, response, time):
#         log_data = {
#             'timestamp': datetime.now().strftime("%d %B, %Y | %H:%M:%S %p"),
#             'ip': request.remote,
#             'method': request.method,
#             'path': request.path,
#             'duration': f"{time}s",
#             'status': response.status,
#         }

#         log_message = json.dumps(log_data, indent=4)
#         self.logger.info(log_message)


# class Router(web.View):
#     def __init__(self, app):
#         self.app = app

#     def add_view(self, path, view):
#         self.app.router.add_view(path, view)

#     def __get_route(self, path, view):
#         return web.get(path, view)

#     def add_path(self, path, view, methods=["GET"]):
#         self.app.router.add_route(self.__get_route(path, view))


class App:
    def __init__(self):
        self.basic_config = logging.basicConfig(
            level=logging.DEBUG, format="%(message)s"
        )
        self.app = self.__app
        self._router = Router(self.app)

    def basicConfig(self, level=logging.DEBUG, format="%(message)s"):
        self.basic_config = logging.basicConfig(level=level, format=format)

    # async def init_db(self):
    #     await database.init()

    async def init_route(self):
        self._router.register(urls)
        self.app.router.add_routes(self._router.get_routes())
        self.app.router.add_static("/media", "media", name="media")

    @property
    def __app(self):
        from core.middlewares import middlewares

        return web.Application(middlewares=middlewares)
        # pass

    async def add_view(self, path, view, methods=["GET"]):
        self._router.add_view(path, view)

    def add_path(self, path, view, methods=["GET"]):
        self._router.add_path(path, view)

    async def run(
        self,
        debug=False,
        host="127.0.0.1",
        port=7000,
        middleware=[],
        access_log_format="* %t - %r (%s) - Time: %T Sec - Size: %b Bytes",
        socketio=False,
        base_dir=None,
        secret=None,
    ):
        if base_dir:
            # set base dir into environment variable
            os.environ["BASE_DIR"] = base_dir
            if socketio:
                # from utils.aiosocketio import sio
                from utils.aiosocketio.main import sio

            await sio.attach(app=self.app)
        reload = "--reload" in sys.argv
        if not reload:
            print(
                f"⏲️   {datetime.now().strftime('%d %B, %Y | %H:%M:%S %p')}\n🚀  Server is starting..."
            )
            if debug:
                self.basicConfig()
                logging.info("🪲   Debug mode is on")
                # await self.init_db()
                await self.init_route()
                # await track()
                reloader.start()
            else:
                print()
                # await self.init_db()
                await self.init_route()
                # await track()
        if reload:
            self.basicConfig()
            print()
            # await self.init_db()
            await self.init_route()
            # await track()
            reloader.start()

        if host == "0.0.0.0":
            running_info = f"Server started at http://{host}:{port}"
            logger.info(running_info, label="🚀 ")
        else:
            running_info = f"Server started at http://{host}:{port}\n"
            logger.info(running_info, label="🚀 ")
        self.app["__secret__"] = secret
        await web._run_app(
            self.app,
            host=host,
            port=port,
            # access_log_format=access_log_format,
            access_log_class=AccessLogger,
            print=None,
        )
        # await web._run_app(self.app, host=host, port=port, access_log_class=AccessLogger, print=print(running_info+"\n"))


# middlewares = [error_middleware]
app = App()
# app.add_view("/imran", GetApi)
