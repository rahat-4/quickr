from sqlalchemy import MetaData

import asyncio, os
from dotenv import load_dotenv, dotenv_values

from database.appdb import events
from database.appdb.models import Model
from database.appdb.base import SessionLocal, engine, Base
from database.appdb.connector import basedb
from database.table import Base as TableBase
from database.constructor.models import Logic, Group
from database.events.handle import EventManager

config = dotenv_values(".env")


async def create_model():
    # meta = MetaData()
    async with basedb.engine().begin() as conn:
        await conn.run_sync(TableBase.metadata.create_all)


async def main():
    base_dir = os.path.dirname(os.path.realpath(__file__))
    from utils.init import app

    event = EventManager(engine)
    await event.register_events()

    host = config.get("HOST")
    port = config.get("PORT")
    debug = config.get("DEBUG") == "true"
    secret = config.get("SECRET")
    await app.run(
        debug=debug,
        host=host,
        port=port,
        socketio=True,
        base_dir=base_dir,
        secret=secret,
    )


if __name__ == "__main__":
    asyncio.run(create_model())
    asyncio.run(main())
