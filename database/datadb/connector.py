"""
Title: Update session function
Author: Mainul Islam Rahat
Datetime: 24-09-2024 11:55 am
dependencies: 
"""

from abc import ABC, abstractmethod

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError


class BaseConnector(ABC):
    __dialect__ = None
    __base__ = declarative_base()

    def __init__(self, username, password, host, port, dbname):
        self.username = username
        self.password = password
        self.host = host
        self.port = port
        self.dbname = dbname

    @abstractmethod
    def engine(self):
        pass

    @property
    def session(self):
        engine = self.engine()
        session = sessionmaker(
            bind=engine, class_=AsyncSession, expire_on_commit=False, autoflush=False
        )
        return session

    @abstractmethod
    async def check_connection(self):
        pass


class PostgreSQLConnector(BaseConnector):
    __dialect__ = "PostgreSQL"

    def engine(self):
        engine = create_async_engine(
            f"postgresql+asyncpg://{self.username}:{self.password}@{self.host}:{self.port}/{self.dbname}",
            connect_args={"timeout": 5},
        )
        return engine

    async def check_connection(self):
        engine = self.engine()
        try:
            async with engine.connect() as connection:
                await engine.dispose()
                return True, "Successfully connected"
        except Exception as e:
            exception_type = type(e).__name__
            match exception_type:
                case "TimeoutError":
                    return (
                        False,
                        "Connection timeout, please check your database address and try again",
                    )
                case "ConnectionRefusedError":
                    return (
                        False,
                        "Connection refused, please check your database address and try again",
                    )
                case "InvalidPasswordError":
                    return False, "Authentication failed"
                               
                case "InvalidCatalogNameError":
                    # If the database doesn't exist
                    return await self.create_database()  

                case _:
                    return (
                        False,
                        "Operation failed, please check your database address and try again",
                    )
                
    async def create_database(self):        
        engine = create_async_engine(
            f"postgresql+asyncpg://{self.username}:{self.password}@{self.host}:{self.port}",
            connect_args={"timeout": 5},
        )
        try:
            async with engine.connect() as connection:
                await connection.execution_options(isolation_level="AUTOCOMMIT")  
                await connection.execute(text(f'CREATE DATABASE "{self.dbname}"'))
                return True, f"Database '{self.dbname}' created successfully."
        except Exception as e:
            return False, str(e)
        
   
class MySQLConnector(BaseConnector):
    __dialect__ = "MySQL"

    def engine(self):
        engine = create_async_engine(
            f"mysql+aiomysql://{self.username}:{self.password}@{self.host}:{self.port}/{self.dbname}",
            connect_args={"connect_timeout": 5},
        )
        return engine

    async def check_connection(self):

        engine = self.engine()
        try:
            async with engine.connect() as connection:
                await engine.dispose()
                return True, "Successfully connected"
        except Exception as e:
            error_code = int(e.args[0].split("(")[2].split(",")[0].strip())
            match error_code:
                case 2003:
                    return (
                        False,
                        "Connection refused, please check your database address and try again",
                    )
                case 1045:
                    return False, "Authentication failed"
                               
                case 1049:
                    # If the database does not exist
                    return await self.create_database()
                case 1040:
                    return False, "Reaches the maximum number of client connections"
                case _:
                    return (
                        False,
                        "Operation failed, Place check your database address and try again",
                    )
    async def create_database(self):
        engine = create_async_engine(
            f"mysql+aiomysql://{self.username}:{self.password}@{self.host}:{self.port}",  # Connect to the MySQL server
            connect_args={"connect_timeout": 5},
        )
        try:
            async with engine.connect() as connection:
                await connection.execution_options(isolation_level="AUTOCOMMIT")  
                await connection.execute(text(f'CREATE DATABASE `{self.dbname}`'))
                return True, f"Database '{self.dbname}' created successfully."
        except Exception as e:
            return False, str(e)


class SQLiteConnector(BaseConnector):
    __dialect__ = "SQLite"

    def __init__(self, path):
        self.path = path

    def engine(self):
        engine = create_async_engine(
            f"sqlite+aiosqlite:///{self.path}",
            connect_args={"check_same_thread": False},
        )
        return engine

    async def check_connection(self):
        engine = self.engine()
        try:
            async with engine.connect() as connection:
                await engine.dispose()
                return True, "Successfully connected"
        except Exception as e:
            return False, str(e)




