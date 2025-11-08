"""
Title: Add filtering functionality with support for a list of data
Author: Mainul Islam Rahat
Datetime: 09-10-2024 09:00 am
dependencies: 
"""

"""
Title: Bug Fixes
Author: Fahad Hossain
Datetime: 08-10-2024 12:00 PM
dependencies: 
"""


"""
Title: Add get_or_create, create_or_update , select_for_update functionality
Author: Shabrina Shara
Datetime: 14-10-2024 12:31 PM
dependencies: 
"""

import asyncio

from datetime import datetime, date, timedelta
from sqlalchemy.orm import selectinload, load_only, relationship, joinedload, defer
from sqlalchemy import select, delete, func, and_, update, MetaData, or_
from sqlalchemy.inspection import inspect
from sqlalchemy.orm.attributes import InstrumentedAttribute
from utils.exceptions.validation import ValidationError
from sqlalchemy.orm import aliased


class ResultSerializer:
    def __init__(self, results=[]):
        self.results = results  # Assume results is a list or async iterable

    async def __aiter__(self):
        for item in self.results:
            yield item  # Yield each item for async iteration

    @property
    async def __json__(self):
        if not self.results:
            return {}
        # Implement JSON serialization if needed
        return [await item.__json__ for item in self.results]

    async def exist(self):
        if not self.results:
            return 0
        if len(self.results) > 0:
            return True
        else:
            return False


class Query:
    def __init__(self, connector, table=None):
        """
        Initialize the database action class.
        This class provides methods for performing CRUD operations on the database.
        """
        self.connector = connector
        self.table = table
        # self.__selected_columns = table.__table__.columns.keys()
        self.__selected_columns = []
        self.__exclude_columns = []
        self.__matcher = {}
        self.__select_related = []
        self.__exclude_rows = {}
        self.__single = False
        self.__depth = 0
        self.query = None
        self.__order_by = []
        self.__sort_order = None
        self.__limit = None
        self.__for_update = False  # Add a flag for "SELECT FOR UPDATE"

    def find(self, args: dict = {} or []):
        self.__matcher = args
        return self

    def exclude(self, args: dict = {}):
        self.__exclude_rows = args
        return self

    def select_related(self, *columns):
        self.__select_related = self.__select_related + list(columns)
        return self

    def sort_order(self, order):
        self.__sort_order = order
        return self

    async def exists(self):
        return await self.count() > 0

    async def __find_one(self, args: dict = {} or []):
        result = self.find(args)
        total_records = await result.count()
        if total_records > 1:
            raise ValueError("More than one record found.")
        elif total_records == 0:
            return None
        else:
            return await result.first()

    def find_one(self, args: dict = {} or []):
        self.__single = True
        self.__matcher = args
        # result = self.find(args)
        # total_records = await result.count()
        # if total_records > 1:
        #     raise ValueError("More than one record found.")
        # elif total_records == 0:
        #     return None
        # else:
        #     return await result.first()
        return self

    def order_by(self, *args):
        # Ensure query is initialized properly
        self.__order_by = self.__order_by + list(args)
        return self

    def limit(self, limit):
        self.__limit = limit
        return self

    def only(self, *args) -> "Query":
        self.__selected_columns = args
        return self

    def ignore(self, *args):
        for arg in args:
            if arg not in self.table.__table__.c:
                raise ValueError(
                    f"Column '{arg}' is not valid for table '{self.table.__tablename__}'"
                )
        self.__exclude_columns.extend(args)
        return self

    def select_for_update(self):
        """
        Enable SELECT FOR UPDATE locking on the query.
        This ensures that the rows selected are locked for updates, preventing other
        transactions from modifying them until the current transaction completes.
        """
        self.__for_update = True
        return self

    async def _get_filters(self):
        filters = []
        joins = []

        # Build the matcher filters (regular conditions)
        matcher_filters, matcher_joins = self._build_filters(
            self.__matcher, exclude=False
        )
        filters.extend(matcher_filters)
        joins.extend(matcher_joins)

        # Build the exclude filters (exclude conditions)
        exclude_filters, exclude_joins = self._build_filters(
            self.__exclude_rows, exclude=True
        )
        filters.extend(exclude_filters)
        joins.extend(exclude_joins)
        return filters, joins

    def _build_filters(self, conditions, exclude=False):
        filters = []
        joins = []  # To keep track of any joins needed for related models

        if not isinstance(conditions, dict) and not isinstance(conditions, list):
            raise ValueError("Conditions must be either a list or a dictionary.")

        if isinstance(conditions, dict):
            # Handle 'AND' or 'OR' for nested conditions
            if "AND" in conditions:
                and_filters = []
                for sub_condition in conditions["AND"]:
                    sub_filters, sub_joins = self._build_filters(sub_condition, exclude)
                    and_filters.extend(sub_filters)
                    joins.extend(sub_joins)
                filters.append(and_(*and_filters))  # Combine with AND

            if "OR" in conditions:
                or_filters = []
                for sub_condition in conditions["OR"]:
                    sub_filters, sub_joins = self._build_filters(sub_condition, exclude)
                    or_filters.extend(sub_filters)
                    joins.extend(sub_joins)
                filters.append(or_(*or_filters))  # Combine with OR

            # Process individual column conditions
            for column_name, condition in conditions.items():
                if column_name in ["AND", "OR"]:
                    continue

                # Split the column_name by "." to handle nested relationships
                relationship_chain = column_name.split(".")
                current_model = self.table  # Start with the main model
                column = None

                # Iterate through the relationship chain
                for idx, relationship_name in enumerate(relationship_chain):
                    if idx == len(relationship_chain) - 1:
                        # If we're at the last part of the chain, it's the actual column to filter
                        column = getattr(current_model, relationship_name, None)
                        if column is None:
                            raise ValueError(
                                f"Invalid column name: '{relationship_name}' on model '{current_model.__name__}'"
                            )
                    else:
                        # Handle the relationship
                        related_model_attr = getattr(
                            current_model, relationship_name, None
                        )
                        if related_model_attr is None:
                            raise ValueError(
                                f"Invalid related model: '{relationship_name}' on model '{current_model.__name__}'"
                            )

                        joins.append(
                            related_model_attr
                        )  # Add the join for this relationship
                        current_model = (
                            related_model_attr.property.mapper.class_
                        )  # Move to the related model

                # Check if column was successfully assigned
                if column is not None:
                    # Build filters based on filter type
                    filter_type = condition.get("filter", "exact")
                    value = condition.get("value")

                    if filter_type == "exact":
                        filters.append(
                            column == value if not exclude else column != value
                        )
                    elif filter_type == "iexact":
                        filters.append(
                            func.lower(column) == value.lower()
                            if not exclude
                            else func.lower(column) != value.lower()
                        )
                    elif filter_type == "contains":
                        filters.append(
                            column.contains(value) if not exclude else column != value
                        )
                    elif filter_type == "icontains":
                        filters.append(
                            func.lower(column).contains(value.lower())
                            if not exclude
                            else func.lower(column) != value.lower()
                        )
                    elif filter_type == "date_range":
                        start_date = condition.get("start_date")
                        end_date = condition.get("end_date")
                        if not start_date or not end_date:
                            raise ValueError(
                                "Both 'start_date' and 'end_date' must be provided."
                            )

                        start_dt = datetime.fromisoformat(start_date)
                        end_dt = datetime.fromisoformat(end_date)

                        if end_dt < start_dt:
                            raise ValueError(
                                "end_date must not be earlier than start_date."
                            )

                        if exclude:
                            filters.append(
                                ~column.between(start_dt, end_dt + timedelta(days=1))
                            )
                        else:
                            filters.append(
                                column.between(start_dt, end_dt + timedelta(days=1))
                            )

                    elif filter_type == "null":
                        filters.append(
                            column.is_(None) if not exclude else column.isnot(None)
                        )

                    elif filter_type == "not_null":
                        filters.append(
                            column.isnot(None) if not exclude else column.is_(None)
                        )

                    elif filter_type == "in":
                        if isinstance(value, list):
                            filters.append(
                                column.in_(value) if not exclude else ~column.in_(value)
                            )
                else:
                    raise ValueError(f"Column not found for condition: '{column_name}'")

        elif isinstance(conditions, list):
            # Handle lists of conditions (implicit AND)
            and_filters = []
            for sub_condition in conditions:
                sub_filters, sub_joins = self._build_filters(sub_condition, exclude)
                and_filters.extend(sub_filters)
                joins.extend(sub_joins)
            filters.append(and_(*and_filters))
        return filters, joins

    async def __joining(self, query):
        """Join the related tables based on the specified depth."""

        str(query.compile())

        for relation in self.__select_related:
            relation_parts = relation.split(".")
            current_model = self.table
            last_attribute = None  # Track the last attribute loaded

            # Dynamically build the joinedload options
            joinedload_chain = None

            for index, part in enumerate(relation_parts):
                # Get the attribute from the current model
                attribute = getattr(current_model, part, None)

                # Check if the attribute exists and is an InstrumentedAttribute
                if isinstance(attribute, InstrumentedAttribute):
                    # Move to the next model in the relationship chain
                    current_model = attribute.property.mapper.class_

                    # Dynamically build the joinedload chain
                    if joinedload_chain is None:
                        joinedload_chain = joinedload(attribute)
                    else:
                        joinedload_chain = joinedload_chain.joinedload(attribute)

                    last_attribute = attribute

            # Apply the dynamically built joinedload chain if available
            if joinedload_chain:
                query = query.options(joinedload_chain)

        return query

    async def get_queryset(self):
        filters, joins = await self._get_filters()
        fields = []

        # Select specific columns if they are provided, otherwise select the whole table
        if self.__selected_columns:
            fields = [
                getattr(self.table, column, None)
                for column in self.__selected_columns
                if column not in self.__exclude_columns
            ]
        elif self.__exclude_columns:
            fields = [
                getattr(self.table, column, None)
                for column in self.table.__table__.columns.keys()
                if column not in self.__exclude_columns
            ]

        if fields:
            query = select(self.table).where(and_(*filters)).options(load_only(*fields))
        else:
            query = select(self.table).where(and_(*filters))

        # Apply joins dynamically from the `joins` list
        for related_model_attr in joins:
            query = query.join(related_model_attr)

        if self.__select_related:
            query = await self.__joining(query)

        if self.__order_by:
            for column in self.__order_by:
                desc = column.startswith("-")
                column = getattr(self.table, column[1:] if desc else column, None)
                if column:
                    query = query.order_by(*[column.desc() if desc else column])

        if self.__limit:
            query = query.limit(self.__limit)

        if self.__sort_order:

            if self.__sort_order == "Ascending":
                query = query.order_by(self.table.id.asc())
            elif self.__sort_order == "Descending":
                query = query.order_by(self.table.id.desc())

        # Apply FOR UPDATE lock if set
        if self.__for_update:
            query = query.with_for_update()

        return query

    async def first(self):
        result = await self.execute()
        if result:
            return result.scalars().first()

    async def last(self):
        query = (await self.get_queryset()).order_by(self.table.id.desc())
        result = await self.execute(query=query)
        if result:
            return result.scalars().first()

    async def count(self):
        query = await self.get_queryset()
        count_query = select(func.count()).select_from(query.subquery())
        result = await self.execute(count_query)
        if result:
            return result.scalar()

    async def get_or_create(self, defaults: dict = None, **kwargs):
        """
        Retrieve an object if it exists, otherwise create a new one with the provided data.
        """
        defaults = defaults or {}
        filters = {}
        for key, value in kwargs.items():
            if isinstance(value, dict) and "filter" in value and "value" in value:
                filters[key] = value
            else:
                filters[key] = {"filter": "exact", "value": value}

        obj = await self.find_one(filters)
        if obj:
            return obj, False

        create_kwargs = {**{k: v["value"] for k, v in filters.items()}, **defaults}
        obj = await self.insert(**create_kwargs)
        return obj, True

    async def create_or_update(self, defaults: dict = None, **kwargs):
        """
        Update an object if it exists, otherwise create a new one.
        """
        defaults = defaults or {}
        filters = {}

        for key, value in kwargs.items():
            if isinstance(value, dict) and "filter" in value and "value" in value:
                filters[key] = value
            else:
                filters[key] = {"filter": "exact", "value": value}

        obj = await self.find_one(filters)

        if obj:
            update_kwargs = {**defaults}
            await self.update(obj.id, **update_kwargs)
            return obj
        else:
            create_kwargs = {k: v["value"] for k, v in filters.items()}
            create_kwargs.update(defaults)
            obj = await self.insert(**create_kwargs)
            return obj

    async def insert(self, **kwargs) -> object:
        from database.appdb.manager.model_manager import ModelManager

        """
        Insert an object into the database.
        This method inserts an object into the database using the provided arguments.

        Args:
            table: The table to insert into.
            **kwargs: The arguments to insert.

        Returns:
            An object.
        """

        from database.appdb.models import Model

        async with self.connector.session() as session:
            new_obj = self.table(**kwargs)

            if new_obj.__tablename__ == "model":
                await ModelManager().create_model(new_obj.database_id, new_obj.name)

            if new_obj.__tablename__ == "field":
                model = await Model.objects.find_one(
                    {"id": {"filter": "exact", "value": new_obj.model_id}}
                )
                if not model.is_payload:
                    await ModelManager().add_field(**kwargs)

            session.add(new_obj)

            await session.commit()
            await session.refresh(new_obj)

        return new_obj

    # TODO: This function is under construction
    async def update(self, id: int, **kwargs) -> None:
        """
        Update an object in the database.
        This method updates an object in the database using the provided arguments.

        Args:
            id: The id of the object to update.
            **kwargs: The arguments to update.
        """
        # async with self.connector.session() as session:
        #     stmt = (
        #         update(self.table)
        #         .where(self.table.__table__.c.id == id)
        #         .values(**kwargs)
        #     )

        #     # Execute the statement
        #     result = await session.execute(stmt)

        #     # Commit the transaction
        #     await session.commit()

        #     # Check if any row was updated
        #     if result.rowcount == 0:
        #         raise ValueError(f"No record found.")
        #     else:
        #         return await self.find_one({"id": {"filter": "exact", "value": id}})

        """
        Title: Update a record
        Author: Md Hafizur Rahman
        Datetime: 27-10-2024 3:39 PM
        dependencies: to handle the update event
        """

        async with self.connector.session() as session:
            # Retrieve the instance to be updated
            instance = await session.get(self.table, id)

            if not instance:
                raise ValueError("No record found.")

            # Update attributes
            for key, value in kwargs.items():
                setattr(instance, key, value)

            # Commit to trigger the after_update event
            await session.commit()

            return instance

    # async def delete(self):
    #     from database.appdb.manager.model_manager import ModelManager

    #     result = 0

    #     query = await self.table.objects.find(self._Query__matcher)
    #     query_list = await query.__json__

    #     model_manager = ModelManager()
    #     for q in query_list:
    #         await model_manager._get_connector(q["database_id"])
    #         if self.table.__database__.dbname.lower() == "test":
    #             await model_manager.delete_model(q["name"])

    #         async with self.connector.engine().begin() as conn:
    #             query = delete(self.table).where(self.table.name == q["name"])
    #             result = await conn.execute(query)

    #     await self.connector.engine().commit()

    #     return result

    """
    Title: Delete all instances matching the query
    Author: Md Hafizur Rahman
    Datetime: 27-10-2024 3:00 PM
    perpuse: to handle delete event for delete instance 
    """

    async def delete(self):
        from database.appdb.manager.model_manager import ModelManager

        result = 0
        # Find all instances matching the query criteria
        query = await self.table.objects.find(self._Query__matcher)
        query_list = await query.__json__

        model_manager = ModelManager()

        for q in query_list:
            # Get the database connector for the specific database ID
            await model_manager._get_connector(q["database_id"])

            # Specific logic based on database name
            if self.table.__database__.dbname.lower() == "test":
                await model_manager.delete_model(q["name"])

            # Retrieve the ORM instance and delete it using the session
            async with self.connector.session() as session:
                instance = await session.get(self.table, q["id"])

                if instance:
                    await session.delete(instance)
                    await session.commit()
                    result += 1

        return result

    """# TODO: This function is under construction
    async def bulk_update(self, kwargs) -> None:
        if not self.table.__database__.dbname.lower() == "test":
            query = await self.table.objects.find(self._Query__matcher)
            query_list = await query.__json__
            result = 0

            for q in query_list:
                from database.appdb.manager.model_manager import ModelManager

                model_manager = ModelManager()
                await model_manager._get_connector(q["database_id"])
                model = await model_manager.get_model(q["name"])

                async with self.connector.session() as session:

                    stmt = update(model).values(kwargs)

                    # Execute the statement
                    result = await session.execute(stmt)

                    # Commit the transaction
                    await session.commit()

                    # Check if any row was updated
                    if result.rowcount == 0:
                        raise ValueError(f"No record found.")
                    else:
                        result += 1

            return query_list"""

    async def bulk_update(self, conditions=None, **kwargs) -> None:
        """
        Update multiple records based on specified conditions and kwargs.

        Args:
            conditions: A list of conditions to match records.
            **kwargs: Fields to update in the matched records.

        Returns:
            The count of updated records.
        """
        if not kwargs:
            raise ValueError("No fields provided for update")

        # Fetch matching records
        query = await self.table.objects.find(self._Query__matcher)
        query_list = await query.__json__

        updated_count = 0

        for q in query_list:
            from database.appdb.manager.model_manager import ModelManager

            model_manager = ModelManager()
            await model_manager._get_connector(q["database_id"])
            model = await model_manager.get_model(q["name"])

            filtered_kwargs = {
                k: v for k, v in kwargs.items() if k in model.__table__.columns.keys()
            }
            if not filtered_kwargs:
                raise ValueError("None of the provided fields are valid for update")

            async with model_manager.connector.session() as session:
                stmt = update(model).values(**filtered_kwargs)

                if conditions:
                    for condition in conditions:
                        field_name, filter_info = next(iter(condition.items()))
                        filter_type = filter_info["filter"]
                        field_value = filter_info["value"]

                        if hasattr(model, field_name):
                            if filter_type == "exact":
                                stmt = stmt.where(
                                    getattr(model, field_name) == field_value
                                )
                        else:
                            raise ValueError(
                                f"Field {field_name} does not exist in model {q['name']}"
                            )

                result = await session.execute(stmt)
                await session.commit()
                updated_count += result.rowcount

                if result.rowcount == 0:
                    raise ValueError(
                        f"No record found for {q['name']} with specified conditions."
                    )

        return updated_count

    # async def reload_model_mappings(self):
    #     """Ensure the model mappings are reloaded in SQLAlchemy."""
    #     from sqlalchemy.orm import clear_mappers
    #     from database.appdb.manager.model_manager import ModelManager

    #     # Clear existing SQLAlchemy mappers
    #     clear_mappers()

    #     # Reload the model mappings
    #     await ModelManager().load_all_models()

    async def execute(self, query=None):
        try:
            _query = query if query is not None else await self.get_queryset()
            async with self.connector.session() as session:
                result = await session.execute(_query)
            return result.unique()
        except Exception as e:
            print("Query Error: ", str(e))
            return None

    def __await__(self):
        # here we execute the query and return the result
        if self.__single:
            result = yield from self.__find_one(self.__matcher).__await__()
            return result
        result = yield from self.execute().__await__()
        if result:
            return ResultSerializer(result.scalars().all())
        return ResultSerializer()
