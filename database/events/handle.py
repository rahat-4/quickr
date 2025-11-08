import asyncio
from sqlalchemy import event
from sqlalchemy.ext.declarative import declarative_base
from database.table import Base
from database.appdb.models import Model


class EventManager:
    def __init__(self, engine):
        self.engine = engine
        self.loop = asyncio.get_event_loop()

    async def table_list(self):
        # Retrieve a list of all models in the Base registry
        model_classes = [mapper.class_ for mapper in Base.registry.mappers]
        return model_classes

    async def modelsRecordToTableList(self):
        records = await Model.objects.find({})
        records = await records.__json__
        return records

    async def register_events(
        self,
    ):

        # Setup listeners for global events on all models
        event.listen(Model, "after_insert", self._sync_handle_event("insert"))
        event.listen(Model, "after_update", self._sync_handle_event("update"))
        event.listen(Model, "after_delete", self._sync_handle_event("delete"))

    def _sync_handle_event(self, event_type):

        async def async_event_handler(mapper, connection, target):
            print(f"Event triggered: {event_type} on {target}")

            if event_type == "insert":
                await handle_insert(target)
            elif event_type == "update":
                await handle_update(target)
            elif event_type == "delete":
                await handle_delete(target)

        def sync_event_handler(mapper, connection, target):
            asyncio.run_coroutine_threadsafe(
                async_event_handler(mapper, connection, target), self.loop
            )

        return sync_event_handler


async def handle_insert(instance):
    pass


async def handle_update(instance):
    pass


async def handle_delete(instance):
    pass
