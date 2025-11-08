from sqlalchemy import Table, Column, Integer, String, Text, MetaData
from .inspect import Inspector
from database.inspector.db import InspectorFactory
import aiosqlite
from sqlalchemy.orm import sessionmaker
from database.appdb.models import Model, Field, Database
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from sqlalchemy.future import select
from sqlalchemy import update
from database.appdb.enums import FieldType, RelationType, OnDeleteType
import re


class SchemaTransfer:
    def __init__(self, db_engine, sqlite_engine, dbid):
        # Initialize SQLAlchemy engine
        self.db_engine = db_engine

        # SQLite connection URL
        self.sqlite_engine = sqlite_engine

        self.dbid = dbid

    async def get_db_tables_and_columns(self, tables=None):

        # Get all tables and columns using SQLAlchemy inspector
        inspector = InspectorFactory.get_inspector(self.db_engine, self.dbid)
        table_columns = await inspector.get_tables_and_columns()
        if not tables:
            return table_columns
        # Use a set to avoid duplicates
        _tables = set()
        to_process = set(tables or []) if tables else set()

        # Process each table in the input list
        for table in to_process:
            await self._add_referred_tables(table, table_columns, _tables)

        # Build the final output
        final_tables = [
            table for table in table_columns["tables"] if table["name"] in _tables
        ]

        # Update table_columns to include only the selected tables and their referred tables
        table_columns["tables"] = final_tables

        return table_columns

    async def _add_referred_tables(self, table_name, table_columns, _tables):
        # Find and process the current table
        for table in table_columns["tables"]:
            if table["name"] == table_name:
                _tables.add(table_name)

                # Process foreign keys for referred tables
                for foreign_key in table["foreign_keys"]:
                    referred_table = foreign_key["referred_table"]
                    if referred_table not in _tables:  # Avoid reprocessing
                        _tables.add(referred_table)
                        # Recursively add referred tables of the referred table
                        await self._add_referred_tables(
                            referred_table, table_columns, _tables
                        )

        # Find parent tables for the current table
        for current_table in table_columns["tables"]:
            for foreign_key in current_table["foreign_keys"]:
                referred_table = foreign_key["referred_table"]
                if (
                    referred_table == table_name
                    and current_table["name"] not in _tables
                ):
                    _tables.add(current_table["name"])

    async def insert_tables_to_model(self, engine: aiosqlite, db_tables: list):
        # Create a new session using SQLAlchemy's async engine and session
        async_session = sessionmaker(
            bind=engine, expire_on_commit=False, class_=AsyncSession
        )

        async with async_session() as session:
            try:
                # First pass: Insert models and their fields without foreign keys
                for table in db_tables:
                    model_id = await self._insert_model_and_fields(session, table)

                    # Store foreign key information for the second pass
                    if table.get("foreign_keys"):
                        table["model_id"] = model_id

                # Second pass: Insert foreign keys after models are processed
                for table in db_tables:
                    if table.get("foreign_keys"):
                        await self._insert_foreign_keys(session, table)
            except Exception as e:
                await session.rollback()  # Rollback in case of error
                print(f"An error occurred: {str(e)}")
                raise e  # Re-raise the exception to ensure it's caught upstream

            finally:
                await session.close()

        return True

    # async def _insert_model_and_fields(self, session, table):
    #     """
    #     Insert model and fields into the database (without foreign keys).
    #     """

    #     # Check if the model already exists in the 'model' table
    #     existing_model = await session.execute(
    #         select(Model).filter_by(name=table["name"])
    #     )
    #     existing_model = existing_model.scalars().first()
    #     get_db = await Database.objects.find_one(
    #         {"id": {"filter": "exact", "value": self.dbid}}
    #     )

    #     if existing_model is None:
    #         # Model does not exist, create a new entry in the 'model' table
    #         model_entry = Model(
    #             name=table["name"],
    #             description="auto generated",
    #             database=get_db,
    #         )
    #         session.add(model_entry)
    #         await session.flush()  # Flush to generate the model ID
    #         model_id = model_entry.id
    #     else:
    #         # Model exists, retrieve its ID
    #         model_id = existing_model.id

    #     # Check for existing fields in the 'field' table associated with the model
    #     existing_fields = await session.execute(
    #         select(Field).filter_by(model_id=model_id)
    #     )
    #     existing_field_names = {field.name for field in existing_fields.scalars()}

    #     # Insert fields related to the model
    #     for field in table["columns"]:
    #         if field["name"] not in existing_field_names:
    #             field_entry = Field(
    #                 model_id=model_id,
    #                 name=field["name"],
    #                 field_type=field["type"],
    #                 required=not field["nullable"],
    #                 unique=field["unique"],
    #                 primary=field["primary"],
    #                 description="auto generated",
    #             )
    #             session.add(field_entry)
    #             await session.commit()
    #         else:
    #             print(
    #                 f"Field '{field['name']}' already exists for model '{table['name']}', skipping."
    #             )

    #     return model_id

    async def _insert_model_and_fields(self, session, table):
        """
        Insert model and fields into the database (without foreign keys).
        """

        # Check if the model already exists in the 'model' table
        existing_model = await session.execute(
            select(Model).filter_by(name=table["name"])
        )
        existing_model = existing_model.scalars().first()

        # Fetch the Database instance using the correct async ORM method
        get_db = await Database.objects.find_one(
            {"id": {"filter": "exact", "value": self.dbid}}
        )

        # Use session.merge() to avoid session conflicts
        if get_db:
            get_db = await session.merge(get_db)

        if existing_model is None:
            # Model does not exist, create a new entry in the 'model' table
            model_entry = Model(
                name=table["name"],
                description="auto generated",
                database=get_db,  # Use the merged Database instance
                is_generated=True,
            )
            session.add(model_entry)
            await session.flush()  # Ensure model_id is generated after flush
            model_id = model_entry.id
        else:
            # Model exists, retrieve its ID
            model_id = existing_model.id

        # Fetch all existing fields for this model
        existing_fields = await session.execute(
            select(Field).filter_by(model_id=model_id)
        )
        existing_field_names = {field.name for field in existing_fields.scalars()}

        # Insert new fields into the database
        for field in table["columns"]:
            if field["name"] not in existing_field_names:
                kwargs = {}
                field_entry = Field(
                    model_id=model_id,
                    name=field["name"],
                    field_type=field["type"],
                    required=not field["nullable"],
                    unique=field["unique"],
                    primary=field["primary"],
                    is_generated=True,
                    auto_increment=field["autoincrement"],
                    lock=True if field["primary"] else False,
                    description="auto generated",
                )
                session.add(field_entry)
            else:
                print(
                    f"Field '{field['name']}' already exists for model '{table['name']}', skipping."
                )

        # Commit the entire transaction after all changes
        await session.commit()

        return model_id

    async def _insert_foreign_keys(self, session, table):
        """
        Insert foreign key constraints after all models are created.
        """
        model_id = table["model_id"]
        for foreign_key in table["foreign_keys"]:

            referred_model = await session.execute(
                select(Model).filter_by(name=foreign_key["referred_table"])
            )
            referred_model = referred_model.scalars().first()

            if referred_model is None:
                continue

            # Find the field in the referred model
            referred_field = await session.execute(
                select(Field).filter_by(
                    model_id=referred_model.id, name=foreign_key["referred_columns"][0]
                )
            )
            referred_field = referred_field.scalars().first()

            if referred_field is None:
                continue

            # Insert foreign key relationship in the field
            foreign_key_field = await session.execute(
                select(Field).filter_by(
                    model_id=model_id, name=foreign_key["column"]["name"]
                )
            )
            foreign_key_field = foreign_key_field.scalars().first()

            if foreign_key_field:
                match foreign_key["relational_type"]:
                    case "one-to-one":
                        relation_type = RelationType.OneToOne
                    case "one-to-many":
                        relation_type = RelationType.OneToMany
                    case "many-to-many":
                        relation_type = RelationType.ManyToMany

                # Update the field to include the foreign key relationship
                foreign_key_field.relation_type = relation_type
                foreign_key_field.referred_model_id = referred_model.id
                foreign_key_field.related_field = referred_field

                on_delete_value = getattr(foreign_key, "ondelete", None)
                if on_delete_value:
                    try:
                        normalized_value = on_delete_value.replace(" ", "_").upper()
                        foreign_key_field.on_delete = OnDeleteType[
                            normalized_value
                        ].value
                        await session.commit()
                    except KeyError:
                        print(f"Invalid on_delete value: {on_delete_value}")
                    except Exception as e:
                        print(f"Error setting on_delete value '{on_delete_value}': {e}")
                else:
                    print("No on_delete value provided, skipping...")

            else:
                print(
                    f"Field '{foreign_key['column']['name']}' not found in model '{table['name']}', skipping foreign key."
                )
