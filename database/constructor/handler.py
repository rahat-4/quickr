from .models import Group, Logic, GroupLogic, GroupGroup
import json
from aiohttp import web


class Handler:
    async def create_group(self, data):
        group = await Group.objects.insert(**data)
        return await group.__json__ if group else []

    async def create_logic(self, data):
        logic = await Logic.objects.insert(**data)
        return await logic.__json__ if logic else []

    async def create_group_logic(self, data):

        # Check if the record already exists
        existing_group_logic = await GroupLogic.objects.find(
            [
                {
                    "group_id": {"filter": "exact", "value": data.get("group_id")},
                },
                {
                    "logic_id": {"filter": "exact", "value": data.get("logic_id")},
                },
            ]
        ).first()

        # If it doesn't exist, insert it
        if not existing_group_logic:
            group_logic = await GroupLogic.objects.insert(**data)
            return await group_logic.__json__ if group_logic else []

        # Return the existing record in JSON format if it already exists
        return await existing_group_logic.__json__ if existing_group_logic else []

    async def create_group_group(self, data):

        # Check if the record already exists
        existing_group_group = await GroupGroup.objects.find(
            [
                {
                    "parent_group_id": {
                        "filter": "exact",
                        "value": data.get("parent_group_id"),
                    },
                },
                {
                    "child_group_id": {
                        "filter": "exact",
                        "value": data.get("child_group_id"),
                    },
                },
            ]
        ).first()

        # If it doesn't exist, insert it
        if not existing_group_group:
            group_group = await GroupGroup.objects.insert(**data)
            return await group_group.__json__ if group_group else []

        # Return the existing record in JSON format if it already exists
        return await existing_group_group.__json__ if existing_group_group else []

    # query = Group.query
    async def get_group(self, id=None):

        group = await (
            Group.objects.select_related(
                "logic.field",
                "child_groups.logic.field",
            ).find()
            if id is None
            else Group.objects.select_related(
                "logic.field",
                "child_groups.logic.field",
            ).find_one({"id": {"filter": "exact", "value": id}})
        )
        data = await group.__json__ if group else []
        return data

    async def get_logic(self, id=None, depth=True):
        logic = await (
            Logic.objects.select_related(
                "logic",
                "child_groups.logic",
            ).find()
            if id is None
            else Logic.objects.select_related(
                "logic",
                "child_groups.logic",
            ).find_one({"id": {"filter": "exact", "value": id}})
        )
        data = await logic.__json__ if logic else []
        return data

    async def get_group_logic(self, id=None):

        group = await (
            Group.objects.select_related("logic").find()
            if id is None
            else Group.objects.select_related(
                "logic",
            ).find_one({"id": {"filter": "exact", "value": id}})
        )
        data = await group.__json__ if group else []

        return data

    async def get_group_group(self, id=None):
        group = await (
            Group.objects.select_related("child_groups.logic").find()
            if id is None
            else Group.objects.select_related(
                "child_groups.logic",
            ).find_one({"id": {"filter": "exact", "value": id}})
        )
        data = await group.__json__ if group else []
        return data

    async def update_logic(self, id, data):
        logic = await Logic.objects.update(id, **data)
        return await logic.__json__ if logic else []

    async def update_group(self, id, data):
        group = await Group.objects.update(id, **data)
        return await group.__json__ if group else []

    async def update_group_logic(self, data):
        group_logic = await GroupLogic.objects.update(
            group_id=data.get("group_id"), logic_id=data.get("logic_id")
        )
        return await group_logic.__json__ if group_logic else []

    async def update_group_group(self, id, data):
        group_group = await GroupGroup.objects.update(id, **data)
        return await group_group.__json__ if group_group else []

    async def delete_logic(self, id):
        logic = await Logic.objects.delete(id)
        return await logic.__json__ if logic else []

    async def delete_group(self, id):
        group = await Group.objects.delete(id)
        return await group.__json__ if group else []

    async def delete_group_logic(self, id):
        group_logic = await GroupLogic.objects.delete(id)
        return await group_logic.__json__ if group_logic else []

    async def delete_group_group(self, id):
        group_group = await GroupGroup.objects.delete(id)
        return await group_group.__json__ if group_group else []


async def manager(data):
    handler = Handler()


group_handler = Handler()
