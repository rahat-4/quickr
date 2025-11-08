"""
Title: DB operations
Author: Mainul Islam Rahat
Datetime: 24-09-2024 11:55 am
dependencies: 
"""

"""
Title: DB operations
Author: Md Imran Hossain (updated from hafizur's pc)
Datetime: 25-09-2024 12:13 PM
dependencies: 
"""

"""
Title: Bug Fixes
Author: Fahad Hossain
Datetime: 09-10-2024 12:00 PM
dependencies: 
"""

import asyncio

from datetime import datetime, date, timedelta

from sqlalchemy import select, delete, func, and_, update
from sqlalchemy.inspection import inspect
from utils.exceptions.validation import ValidationError


class ResultSerializer:
    def __init__(self, results):
        self.results = results  # Assume results is a list or async iterable

    async def __aiter__(self):
        for item in self.results:
            yield item  # Yield each item for async iteration

    @property
    async def __json__(self):
        # Implement JSON serialization if needed
        return [await item.__json__ for item in self.results]


class DBAction:
    """
    Database Action Class
    This class provides methods for performing CRUD operations on the database.
    """

    def __init__(self, connector, table=None):
        """
        Initialize the database action class.
        This class provides methods for performing CRUD operations on the database.
        """
        self.connector = connector
        self.table = table

    async def _filter(self, args):
        filters = []

        for column_name, condition in args.items():
            if column_name not in self.table.__table__.c:
                return ValidationError(message=f"Invalid column name: '{column_name}'")
            column = self.table.__table__.c[column_name]

            if isinstance(condition, dict):
                filter_type = condition.get("filter", "exact")
                value = condition.get("value")

                if filter_type in ["contains", "icontains"]:
                    filter_func = (
                        func.lower(column).contains(value.lower())
                        if filter_type == "icontains"
                        else column.contains(value, case=True)
                    )
                    filters.append(filter_func)
                elif filter_type in ["exact", "iexact"]:
                    filter_func = (
                        func.lower(column) == value.lower()
                        if filter_type == "iexact"
                        else column == value
                    )
                    filters.append(filter_func)
                elif filter_type == "date":
                    filters.append(
                        column == datetime.fromisoformat(value) + timedelta(days=1)
                    )
                elif filter_type == "date_range":
                    start_date = condition.get("start_date")
                    end_date = condition.get("end_date")
                    if start_date and end_date:
                        start_dt = datetime.fromisoformat(start_date)
                        end_dt = datetime.fromisoformat(end_date)
                        if end_dt < start_dt:
                            raise ValueError(
                                "end_date must not be earlier than start_date."
                            )
                        filters.append(column.between(start_dt, end_dt))

        return filters

    async def find(self, args: dict = {}) -> list:
        """
        Query the database.
        This method queries the database using the provided arguments.

        Args:
            table: The table to query.
            args: A dictionary of arguments to filter the query.

        Returns:
            A list of objects.
        """
        filters = await self._filter(args)
        async with self.connector.session() as session:
            if filters:
                stmt = select(self.table).where(and_(*filters))
            else:
                stmt = select(self.table)
            result = await session.execute(stmt)
            _all = result.scalars().all()
            if _all:
                return ResultSerializer(_all)
            return []

    async def find_one(self, id: int) -> object:
        """
        Find one object in the database.
        This method retrieves one object from the database using the provided id.

        Args:
            table: The table to query.
            id: The id of the object to retrieve.

        Returns:
            An object.
        """
        async with self.connector.session() as session:
            result = await session.execute(select(self.table).filter_by(id=id))
            result = result.scalars().first()
        return result

    async def insert(self, **kwargs) -> object:
        """
        Insert an object into the database.
        This method inserts an object into the database using the provided arguments.

        Args:
            table: The table to insert into.
            **kwargs: The arguments to insert.

        Returns:
            An object.
        """
        async with self.connector.session() as session:
            new_obj = self.table(**kwargs)
            session.add(new_obj)
            await session.commit()
            await session.refresh(new_obj)
        return new_obj

    async def update(self, id: int, **kwargs) -> None:
        """
        Update an object in the database.
        This method updates an object in the database using the provided arguments.

        Args:
            id: The id of the object to update.
            **kwargs: The arguments to update.
        """
        async with self.connector.session() as session:
            stmt = (
                update(self.table)
                .where(self.table.__table__.c.id == id)
                .values(**kwargs)
            )

            # Execute the statement
            result = await session.execute(stmt)

            # Commit the transaction
            await session.commit()

            # Check if any row was updated
            if result.rowcount == 0:
                raise ValueError(f"No record found with id: {id}")
            else:
                return await self.find_one(id)

    async def delete(self, id: int = None) -> None:
        """
        Delete an object from the database.
        This method deletes an object from the database using the provided id.

        Args:
            table: The table to delete from.
            id: The id of the object to delete.
        """
        async with self.connector.session() as session:
            stmt = delete(self.table).where(self.table.__table__.c.id == id)
            await session.execute(stmt)
            await session.commit()

        return None

    async def check_db_connection(self) -> bool:
        """
        Check the database connection.
        This method checks the database connection and returns a boolean indicating
        whether the connection is successful or not.

        Returns:
            A boolean indicating whether the connection is successful or not.
        """
        try:
            async with self.connector.engine().connect() as connection:
                await self.close()
                return True
        except Exception as e:
            return False

    async def close(self) -> None:
        """
        Close the database connection.
        This method closes the database connection.
        """
        await self.connector.engine().dispose()

    @staticmethod
    async def __dict(obj) -> dict:
        """
        Convert an object to a dictionary.
        This method converts an object to a dictionary using the provided object.

        Args:
            obj: The object to convert.

        Returns:
            A dictionary.
        """
        obj_dict = {
            c.key: getattr(obj, c.key) for c in inspect(obj).mapper.column_attrs
        }
        return obj_dict

    @staticmethod
    async def _convert_dates(item):
        """
        Convert datetime.date and datetime.datetime objects in the dictionary to strings.

        Args:
            item (dict): The dictionary to process.

        Returns:
            dict: The processed dictionary with dates converted to strings.
        """
        for key, value in item.items():
            if isinstance(value, date):
                item[key] = value.isoformat()
        return item

    @staticmethod
    async def _result(result) -> list:
        """
        Convert the result to a list of dictionaries.
        This method converts the result to a list of dictionaries using the provided result.

        Args:
            result: The result to convert.

        Returns:
            A list of dictionaries.
        """
        tasks = []
        if result:
            for obj in result:
                tasks.append(DBAction.__dict(obj))
            result = await asyncio.gather(*tasks)

        conversion_tasks = [DBAction._convert_dates(item) for item in result]
        result = await asyncio.gather(*conversion_tasks)

        return result
