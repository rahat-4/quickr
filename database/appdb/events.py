"""
Title: Add events to automatically created default fields 
Author: Mainul Islam Rahat
Datetime: 02-10-2024 01:00 pm
dependencies: 
"""

import asyncio

from sqlalchemy import event

from .base import SessionLocal
from .enums import FieldType
from .models import Field, Model


@event.listens_for(Model, "after_insert")
def receive_after_insert(mapper, connection, target: Model):
    """
    SQLAlchemy event listener that triggers after a new Model instance is inserted.
    This function creates an asyncio task to add default fields to the Model.

    Args:
        mapper (sqlalchemy.orm.Mapper): The SQLAlchemy mapper for the Model class.
        connection (sqlalchemy.engine.Connection): The database connection used for the operation.
        target (Model): The instance of the Model class that has been inserted.

    Returns:
        None
    """
    asyncio.create_task(add_fields(target))


async def add_fields(target: Model) -> None:
    """
    Asynchronously adds default fields (`id`, `created_at`, and `updated_at`)
    to the specified Model instance after it's been inserted into the database.

    Args:
        target (Model): The Model instance to which the fields will be added.

    Returns:
        None
    """
    # await Field.objects.insert(
    #     name="id",
    #     description="Auto created field",
    #     field_type=FieldType.Integer,
    #     required=True,
    #     unique=True,
    #     auto_now_added=True,
    #     primary=True,
    #     model_id=target.id,
    # )
    if target.is_payload:
        return

    field1 = Field(
        name="id",
        description="Auto created field",
        field_type=FieldType.Integer,
        required=True,
        unique=True,
        auto_now_added=True,
        primary=True,
        model_id=target.id,
        lock=True,
        auto_increment=True,
    )
    # await Field.objects.insert(
    #     name="created_at",
    #     description="Auto created field",
    #     field_type=FieldType.DateTime,
    #     required=True,
    #     auto_now_added=True,
    #     model_id=target.id,
    # )
    field2 = Field(
        name="created_at",
        description="Auto created field",
        field_type=FieldType.DateTime,
        required=True,
        auto_now_added=True,
        model_id=target.id,
        lock=True,
    )
    # await Field.objects.insert(
    #     name="updated_at",
    #     description="Auto created field",
    #     field_type=FieldType.DateTime,
    #     required=True,
    #     auto_now=True,
    #     model_id=target.id,
    # )
    field3 = Field(
        name="updated_at",
        description="Auto created field",
        field_type=FieldType.DateTime,
        required=True,
        auto_now=True,
        model_id=target.id,
        lock=True,
    )

    async with Field.__database__.session() as session:
        try:
            session.add(field1)
            await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Error while adding field1: {e}")

        try:
            session.add(field2)
            await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Error while adding field2: {e}")

        try:
            session.add(field3)
            await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Error while adding field3: {e}")
