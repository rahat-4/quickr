"""
Title: Add model manager to (get, create, delete) -> dynamic model, (create, delete) -> dynamic field
Author: Mainul Islam Rahat
Datetime: 24-09-2024 11:55 am
dependencies: 
"""

from alembic.migration import MigrationContext
from alembic.operations import Operations

from sqlalchemy import *
from sqlalchemy.exc import NoSuchTableError

from typing import Any, Type

from database.appdb.models import Database, Field, Model
from database.datadb import db
from database.table import Table as DBTable

from .field_validators import validate_field


class ModelManager:
    """Database manager to create, delete tables, add columns, and manage models."""

    def __init__(self):
        self.connector = None

    async def _get_connector(self, database_id: int) -> tuple[Any, str]:
        """
        Retrieve the database connector for a given database ID and check the connection.

        Args:
            database_id (int): The ID of the database to connect to.
        Returns:
            Tuple[Any, str]: The database connector and a connection message.
        Raises:
            ValueError: If the database or the connection fails.
        """

        database = await Database.objects.find_one(
            {"id": {"filter": "exact", "value": database_id}}
        )
        if not database:
            raise ValueError(f"Database with id {database_id} not found.")

        connector = await db.getdb(database.name)
        connected, message = await connector.check_connection()

        if not connected:
            raise ValueError(f"Failed to connect to database: {message}")

        self.connector = connector

        return connector, message

    async def check_records(self, model_name) -> bool:
        if not self.connector:
            raise ValueError("Connector not initialized. Call _get_connector first.")

        record_list = 0

        model = await self.get_model(model_name)

        records = await model.objects.find()

        if records:
            record_list = await records.__json__

        return len(record_list)

    async def get_model(self, model_name: str) -> Type:
        """
        Dynamically load a model if the corresponding table exists.

        Args:
            model_name (str): The name of the model to load.
        Returns:
            Type: A dynamic model class.
        Raises:
            ValueError: If the connector is not initialized or if the table doesn't exist.
        """

        if not self.connector:
            raise ValueError("Connector not initialized. Call _get_connector first.")

        metadata = MetaData()
        async with self.connector.engine().begin() as conn:

            def sync_inspect(connection):
                inspector = inspect(connection)
                return inspector.has_table(model_name)

            table_exists = await conn.run_sync(sync_inspect)

            if not table_exists:
                raise ValueError(f"'{model_name}' doesn't exist")

            def sync_reflect(connection):
                return Table(model_name, metadata, autoload_with=connection)

            table = await conn.run_sync(sync_reflect)

            dynamic_model = type(
                model_name,
                (DBTable,),
                {"__table__": table, "__database__": self.connector},
            )

            return dynamic_model

    async def create_model(self, database_id: int, model_name: str) -> Type:
        """
        Create a table in the database.

        Args:
            database_id (int): The ID of the database.
            model_name (str): The name of the model (table) to create.
        Returns:
            Type: The dynamically created model.
        Raises:
            ValueError: If the table already exists or connection fails.
            SQLAlchemyError: If there's a SQLAlchemy-specific error during table creation.
        """

        await self._get_connector(database_id)

        metadata = MetaData()
        async with self.connector.engine().begin() as conn:

            def sync_inspect(connection):
                inspector = inspect(connection)
                return inspector.has_table(model_name)

            table_exists = await conn.run_sync(sync_inspect)

            if table_exists:
                raise ValueError(f"Table '{model_name}' already exists")

        attributes = {
            "__tablename__": model_name,
            "__database__": self.connector,
        }
        dynamic_model = type(model_name, (DBTable,), attributes)

        async with self.connector.engine().begin() as conn:
            await conn.run_sync(metadata.create_all, [dynamic_model.__table__])

        return dynamic_model

    async def delete_model(self, model_name: str) -> None:
        """
        Drop a table from the database.

        Args:
            model_id (int): The ID of the model (table) to drop.
        Raises:
            ValueError: If the model or connection is invalid.
            SQLAlchemyError: If there's a SQLAlchemy-specific error during the drop.
        """

        model = await Model.objects.find_one(
            {"name": {"filter": "exact", "value": model_name}}
        )
        if not model:
            raise ValueError(f"Model with id {model_name} not found.")

        await self._get_connector(model.database_id)
        model_instance = await self.get_model(model.name)

        async with self.connector.engine().begin() as conn:
            try:
                await conn.run_sync(model_instance.__table__.drop)
            except NoSuchTableError:
                pass

        model_instance.metadata.remove(model_instance.__table__)

    async def add_field(self, **kwargs: Any) -> None:
        """
        Dynamically update a table in the database by adding a new column.

        Args:
            **kwargs: Keyword arguments containing field information such as model_id and field attributes.
        Raises:
            ValueError: If the model or column data is invalid.
            SQLAlchemyError: If there's a SQLAlchemy-specific error during the column addition.
        """

        model = await Model.objects.find_one(
            {"id": {"filter": "exact", "value": kwargs["model_id"]}}
        )
        if not model:
            raise ValueError(f"Model with id {kwargs['model_id']} not found.")

        await self._get_connector(model.database_id)

        records = await self.check_records(model.name)

        if records > 0 and kwargs["unique"] == True:
            raise ValueError(
                f"{model.name} has {records} records, Before adding a unique field, please delete all records or add default values before adding a unique field."
            )

        column = await validate_field(kwargs)

        async with self.connector.engine().begin() as conn:

            def run_migration(connection):
                mc = MigrationContext.configure(connection)
                ops = Operations(mc)
                column.name = kwargs["name"]
                ops.add_column(model.name, column)

            await conn.run_sync(run_migration)

    async def delete_field(self, field_id: int) -> None:
        """
        Dynamically update a table in the database by deleting a column.

        Args:
            field_id (int): The ID of the field (column) to delete.
        Raises:
            ValueError: If the field or model is invalid.
            SQLAlchemyError: If there's a SQLAlchemy-specific error during the column drop.
        """

        field = await Field.objects.find_one(
            {"id": {"filter": "exact", "value": field_id}}
        )
        if not field:
            raise ValueError(f"Model with id {field_id} not found.")

        model = await Model.objects.find_one(
            {"id": {"filter": "exact", "value": field.model_id}}
        )
        if not model:
            raise ValueError(f"Model with id {field.model_id} not found.")

        await self._get_connector(model.database_id)

        async with self.connector.engine().begin() as conn:

            def run_migration(connection):
                mc = MigrationContext.configure(connection)
                ops = Operations(mc)

                ops.drop_column(model.name, field.name)

            await conn.run_sync(run_migration)
