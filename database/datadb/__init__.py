"""
Title: DB operations
Author: Md Imran Hossain (from hafizur's pc)
Datetime: 25-09-2024 12:13 PM
dependencies: 
"""

from sqlalchemy.ext.asyncio import create_async_engine
from .connector import PostgreSQLConnector, MySQLConnector
from database.appdb import DBAction
from utils.logger import logger


class Database:
    __instance__ = None

    def __new__(self, *args, **kwargs):
        if self.__instance__ is None:
            self.__instance__ = super().__new__(self)
            self.__instance__.database = {}
            self.__instance__.initialized = False
        return self.__instance__

    async def handler(self, dialect, username, password, host, port, dbname, **kwargs):
        match dialect:
            case "postgresql":
                engine = PostgreSQLConnector(username, password, host, port, dbname)
            case "mysql":
                engine = MySQLConnector(username, password, host, port, dbname)
            case _:
                raise Exception("Dialect not found")
        connected, message = await engine.check_connection()
        if not connected:
            return False, message
        return True, engine

    async def reload(self, force=False):
        from database.appdb.models import Database as DBModel

        if force or not self.initialized:
            self.database = {}
            self.initialized = True
            databases = await DBModel.objects.find()
            async for database in databases:
                handler = await self.handler(
                    database.dialect.value,
                    database.username,
                    database.password,
                    database.host,
                    database.port,
                    database.dbname,
                )
                if not isinstance(handler[1], str):
                    self.database[database.name] = {"engine": handler[1]}
                else:
                    logger.error(handler[1])

    async def databases(self):
        if not self.initialized:
            await self.reload()
        dbs = {}
        for dbname, db in self.database.items():
            dbs[dbname] = {
                "dialect": db["engine"].__dialect__.lower(),
                "host": db["engine"].host,
                "port": db["engine"].port,
            }
        return dbs

    async def getdb(self, dbname):
        # if not self.database:
        await self.reload(force=True)
        return self.database[dbname]["engine"]


db = Database()
