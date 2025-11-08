"""
Title: DB operations
Author: Mainul Islam Rahat
Datetime: 24-09-2024 11:55 am
dependencies: 
"""

import asyncio

from datetime import datetime, date

from sqlalchemy import select, delete, func, and_
from sqlalchemy.inspection import inspect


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
        self.connetcor = connector
        self.table = table

    async def query(self, table, args: dict) -> list:
        """
        Query the database.
        This method queries the database using the provided arguments.

        Args:
            table: The table to query.
            args: A dictionary of arguments to filter the query.

        Returns:
            A list of objects.
        """
        filters = []

        for column_name, condition in args.items():
            column = table.__table__.c[column_name]

            if isinstance(condition, dict):
                filter_type = condition.get("filter", "exact")
                value = condition.get("value")

                if filter_type == "contains":
                    filters.append(column.contains(value))
                elif filter_type == "icontains":
                    filters.append(func.lower(column).contains(value.lower()))
                elif filter_type == "exact":
                    filters.append(column == value)
                elif filter_type == "iexact":
                    filters.append(func.lower(column) == value.lower())
                elif filter_type == "date":
                    filters.append(column == datetime.fromisoformat(value))
                elif filter_type == "null":
                    filters.append(column.is_(None))  
                elif filter_type == "not_null":
                    filters.append(column.isnot(None))  
                elif filter_type == "in":
                    if isinstance(value, list):
                        filters.append(column.in_(value))  

                elif filter_type == "date_range":
                    start_date = condition.get("start_date")
                    end_date = condition.get("end_date")
                    if start_date and end_date:
                        filters.append(
                            column.between(
                                datetime.fromisoformat(start_date),
                                datetime.fromisoformat(end_date),
                            )
                        )

        async with self.connetcor.session() as session:
            stmt = select(table).where(and_(*filters))
            result = await session.execute(stmt)

        return await self._result(result)

    async def get(self, table, **kwargs) -> object:
        """
        Get an object from the database.
        This method retrieves an object from the database using the provided arguments.

        Args:
            table: The table to query.
            **kwargs: The arguments to filter the query.

        Returns:
            An object.
        """
        async with self.connetcor.session() as session:
            stmt = select(table).filter_by(**kwargs)
            result = await session.execute(stmt)
        return await self._result(result)

    async def find(self, table=None, **kwargs) -> list:
        """
        Find objects in the database.
        This method retrieves objects from the database using the provided arguments.

        Args:
            table: The table to query.
            **kwargs: The arguments to filter the query.

        Returns:
            A list of objects.
        """
        async with self.connetcor.session() as session:
            stmt = select(self.table)
            result = await session.execute(stmt)
        return await self._result(result)

    async def insert(self, table, **kwargs) -> object:
        """
        Insert an object into the database.
        This method inserts an object into the database using the provided arguments.

        Args:
            table: The table to insert into.
            **kwargs: The arguments to insert.

        Returns:
            An object.
        """
        async with self.connetcor.session() as session:
            session.add(table(**kwargs))
            result = await session.commit()
        return await self._result(result)

    async def update(self, table, id: int, **kwargs) -> None:
        """
        Update an object in the database.
        This method updates an object in the database using the provided arguments.

        Args:
            table: The table to update.
            id: The id of the object to update.
            **kwargs: The arguments to update.
        """
        async with self.connetcor.session() as session:
            stmt = (
                table.__table__.update()
                .where(table.__table__.c.id == id)
                .values(**kwargs)
            )
            await session.execute(stmt)

    async def find_one(self, table, id: int) -> object:
        """
        Find one object in the database.
        This method retrieves one object from the database using the provided id.

        Args:
            table: The table to query.
            id: The id of the object to retrieve.

        Returns:
            An object.
        """
        async with self.connetcor.session() as session:
            stmt = select(table).filter_by(id=id)
            result = await session.execute(stmt)
        return await self._result(result)

    async def delete(self, table, id: int) -> None:
        """
        Delete an object from the database.
        This method deletes an object from the database using the provided id.

        Args:
            table: The table to delete from.
            id: The id of the object to delete.
        """
        async with self.connetcor.session() as session:
            stmt = delete(table).where(table.__table__.c.id == id)
            await session.execute(stmt)
            await session.commit()

    async def delete_all(self, table) -> None:
        """
        Delete all objects from the database.
        This method deletes all objects from the database using the provided table.

        Args:
            table: The table to delete from.
        """
        async with self.connetcor.session() as session:
            stmt = table.__table__.delete()
            await session.execute(stmt)
            await session.commit()

    async def check_db_connection(self) -> bool:
        """
        Check the database connection.
        This method checks the database connection and returns a boolean indicating
        whether the connection is successful or not.

        Returns:
            A boolean indicating whether the connection is successful or not.
        """
        try:
            async with self.connetcor.engine().connect() as connection:
                await self.close()
                return True
        except Exception as e:
            return False

    async def close(self) -> None:
        """
        Close the database connection.
        This method closes the database connection.
        """
        await self.connetcor.engine().dispose()

    async def __dict(self, obj) -> dict:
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

    async def _convert_dates(self, item):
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

    async def _result(self, result) -> list:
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
            for obj in result.scalars():
                tasks.append(self.__dict(obj))
            result = await asyncio.gather(*tasks)

        conversion_tasks = [self._convert_dates(item) for item in result]
        result = await asyncio.gather(*conversion_tasks)

        return result
