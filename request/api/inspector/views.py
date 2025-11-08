"""
Title: Added Clone api
Author: Fahad Hossain
Datetime: 18-10-2024 12:00 PM
dependencies: 
"""

from aiohttp import web

from sqlalchemy.ext.asyncio import create_async_engine

from core.dv import Model as ValidatorModel
from core.dv import fields

from database.appdb.connector import basedb
from database.datadb import db
from database.appdb.models import Database
from database.inspector.blueprint import SchemaTransfer
from database.inspector.db import InspectorFactory
from request.api.restapi import ApiView
from database.appdb.enums import OnDeleteType
from sqlalchemy import MetaData, select, insert


class inspectorView(ApiView):
    async def get(self, *args, **kwargs):
        db_url = "sqlite+aiosqlite:///./database/appdb/app.db"

        engine = create_async_engine(db_url, echo=True)
        inspector = InspectorFactory.get_inspector(engine)

        data_info = await inspector.get_tables_and_columns()  # Await the result
        return web.json_response(data_info)  # Ensure it's not a coroutine


class DbSQLinspectorView(ApiView):
    async def get(self, *args, **kwargs):
        db_id = self.request.query.get("dbid")
        getdb = await Database.objects.find_one(
            {"id": {"filter": "exact", "value": db_id}}
        )

        if not getdb:
            return web.json_response(
                {"error": "Database not found. Please provide a valid database id."}
            )
        engine = (await db.getdb(getdb.name)).engine()

        if engine:
            inspector = InspectorFactory.get_inspector(engine)

            data_info = await inspector.get_tables_and_columns()  # Await the result
            return web.json_response(data_info)  # Ensure it's not a coroutine

        return web.json_response(
            {"error": "Engine not found"}
        )  # Ensure it's not a coroutine


class TransfarValidator(ValidatorModel):
    tables = fields.List(fields.String(), required=False)
    database_id = fields.Integer(required=True)


class SchemaTransformerView(ApiView):
    async def post(self, *args, **kwargs):
        data = await self._content
        validator = TransfarValidator(**data)
        await validator.validate()
        if validator.errors:
            return web.json_response({"error": validator.errors})
        getdb = await Database.objects.find_one(
            {
                "id": {
                    "filter": "exact",
                    "value": validator.validated_data.get("database_id"),
                }
            }
        )

        if not getdb:
            return web.json_response(
                {"error": "Database not found. Please provide a valid database id."}
            )
        engine = (await db.getdb(getdb.name)).engine()
        schema = SchemaTransfer(engine, basedb.engine(), getdb.id)
        on_delete_value = validator.validated_data.get("on_delete")
        if on_delete_value:
            try:
                # Normalize the input if necessary
                normalized_value = on_delete_value.replace(" ", "_").upper()
                OnDeleteType[normalized_value]
            except KeyError:
                return web.json_response(
                    {
                        "error": f"Invalid on_delete value: {on_delete_value}. Valid options are: {[e.value for e in OnDeleteType]}"
                    }
                )

        if validator.validated_data.get("tables"):
            table_info = await schema.get_db_tables_and_columns(
                validator.validated_data.get("tables")
            )
        else:
            table_info = await schema.get_db_tables_and_columns()
        insert_info = await schema.insert_tables_to_model(
            basedb.engine(), table_info["tables"]
        )
        if insert_info:
            # return web.json_response({"success": "Successfully inserted."})
            return web.json_response({"success": table_info})
        return web.json_response({"error": "Failed to insert."})


class CloneDatabaseValidator(ValidatorModel):
    dbname = fields.String(required=False)
    host = fields.String(required=True)
    username = fields.String(required=True)
    password = fields.String(required=True)
    port = fields.Integer(required=True)
    dialect = fields.String(choices=["postgresql", "mysql"])


class CloneDatabaseView(ApiView):
    async def post(self, *args, **kwargs):
        try:
            data = await self._content
            db_id = data.pop("db_id", None)
            source_db = data.pop("source_db", None)
            target_db = data.pop("target_db", None)

            if source_db and db_id:
                return web.json_response(
                    {
                        "error": "Please provide either 'source_db' or 'db_id', not both."
                    },
                    status=400,
                )
            if not source_db and not db_id:
                return web.json_response(
                    {"error": "Either 'source_db' or 'db_id' is required."}, status=400
                )
            if not target_db:
                return web.json_response(
                    {"error": "'target_db' is required."}, status=400
                )

            if source_db:
                source_db_validator = CloneDatabaseValidator(**source_db)
                await source_db_validator.validate()
                if source_db_validator.errors:
                    return web.json_response(
                        {"error": source_db_validator.errors}, status=400
                    )
                source_data = source_db_validator.validated_data
            else:
                source_data = await Database.objects.find_one(
                    {"id": {"filter": "exact", "value": db_id}}
                )

            target_db_validator = CloneDatabaseValidator(**target_db)
            await target_db_validator.validate()
            if target_db_validator.errors:
                return web.json_response(
                    {"error": target_db_validator.errors}, status=400
                )

            target_data = target_db_validator.validated_data

            if not source_data:
                return web.json_response(
                    {"error": "Source database not found."}, status=404
                )

            new_dbname = (
                target_data.get("dbname", f"{source_data.dbname}_copy")
                if db_id
                else target_data.get("dbname", f"{source_data["dbname"]}_copy")
            )

            # Get database connectors
            source_connector = await db.handler(
                source_data.dialect.value if db_id else source_data["dialect"],
                source_data.username if db_id else source_data["username"],
                source_data.password if db_id else source_data["password"],
                source_data.host if db_id else source_data["host"],
                source_data.port if db_id else source_data["port"],
                source_data.dbname if db_id else source_data["dbname"],
            )
            if not source_connector[0]:
                return web.json_response({"error": source_connector[1]}, status=500)

            target_connector = await db.handler(
                target_data["dialect"],
                target_data["username"],
                target_data["password"],
                target_data["host"],
                target_data["port"],
                new_dbname,
            )
            if not target_connector[0]:
                return web.json_response({"error": target_connector[1]}, status=500)

            # Get engines
            source_engine = source_connector[1].engine()
            target_engine = target_connector[1].engine()

            await self._clone_database(source_engine, target_engine)

            return web.json_response(
                {"success": f"Database '{new_dbname}' cloned successfully."}
            )

        except Exception as e:
            return web.json_response(
                {"error": f"Database cloning failed: {str(e)}"}, status=500
            )

    async def _clone_database(self, source_engine, target_engine):
        """
        Clone the structure and data from the source to the target database.

        Args:
            source_engine (Engine): Engine for the source database.
            target_engine (Engine): Engine for the target database.
        """
        metadata = MetaData()

        async with source_engine.begin() as source_conn:
            # Reflect the source database structure
            await source_conn.run_sync(metadata.reflect)

            async with target_engine.begin() as target_conn:
                # Create schema in target database
                await target_conn.run_sync(metadata.drop_all)
                await target_conn.run_sync(metadata.create_all)

                # Copy data table by table
                for table in metadata.sorted_tables:
                    await self._copy_table_data(source_conn, target_conn, table)

    async def _copy_table_data(self, source_conn, target_conn, table, batch_size=1000):
        """
        Copy data from a source table to a target table.

        Args:
            source_conn (Connection): Connection to the source database.
            target_conn (Connection): Connection to the target database.
            table (Table): The table to copy data from.
            batch_size (int, optional): Number of rows to copy per batch. Defaults to 1000.
        """
        offset = 0
        while True:
            select_query = select(table).offset(offset).limit(batch_size)
            result = await source_conn.execute(select_query)
            rows = result.fetchall()

            if not rows:
                break

            # Convert rows to dictionaries and insert
            insert_data = [dict(zip(table.columns.keys(), row)) for row in rows]
            await target_conn.execute(insert(table).values(insert_data))

            offset += batch_size
