from sqlalchemy.ext.declarative import declarative_base, declared_attr
from sqlalchemy.orm import relationship, backref
from sqlalchemy import Column, inspect, DateTime, func, Integer, Sequence
from .action import DBAction
from .query import Query
import enum, inspect
import sqlalchemy

from typing import Any

from .fields import *

from datetime import datetime

Base = declarative_base()


class Manager:
    def __get__(self, instance, owner):
        # return DBAction(owner.__database__, owner)
        return Query(owner.__database__, owner)


class BaseTableMixin:
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    @classmethod
    def __foreignkeys__(cls):
        keys = []
        for coll in cls.__table__.columns:
            if len(list(coll.foreign_keys)) > 0:
                keys.append(coll)
        return keys

    @classmethod
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        # Check if __database__ attribute is set, skip check for abstract base class
        if cls.__name__ != "Table" and not hasattr(cls, "__database__"):
            raise AttributeError(
                f"Class '{cls.__name__}' must define a '__database__' attribute."
            )
        # foreign_keys = cls.__foreignkeys__()
        # for fk in foreign_keys:
        #     cls._add_to_class()

    @classmethod
    def _get_table(cls, model_name=None):
        models = []
        for mapper in cls.registry.mappers:
            model_class = mapper.class_
            models.append(model_class.__name__)
            if model_name:
                if (
                    model_class.__name__ == model_name
                    or model_class.__tablename__ == model_name
                ):
                    return model_class
        if model_name:
            return None
        return models

    @classmethod
    def _columns(cls):
        columns = {}
        for coll in cls.__table__.columns:
            details = {
                "type": (coll_type := coll.type.__class__.__name__),
                "primary": coll.primary_key,
                "nullable": coll.nullable,
                "unique": coll.unique or False,
                "autoincrement": True if coll.autoincrement is True else False,
                "system": coll.system,
                # "python_type": coll.type.python_type.__name__,
                "server_default": coll.server_default,
                "onupdate": coll.onupdate,
            }

            default = getattr(coll, "default", None)
            if default:
                details["default"] = coll.default.__dict__.get("arg", None)

            if coll_type == "String":
                # details["max_length"] = coll.type.max_length
                # details["min_length"] = coll.type.min_length
                details["max_length"] = coll.type.__dict__.get("max_length")
                details["min_length"] = coll.type.__dict__.get("min_length")

            elif coll_type == "DateTime":
                # details["timezone"] = coll.type.timezone
                details["timezone"] = coll.type.__dict__.get("timezone")

            elif coll_type == "Enum":
                # details["choices"] = coll.type.enums  # Enum choices
                details["choices"] = coll.type.__dict__.get("enums")

            elif coll_type == "Integer":
                # details["max_value"] = coll.type.max_value
                # details["min_value"] = coll.type.min_value
                details["max_value"] = coll.type.__dict__.get("max_value")
                details["min_value"] = coll.type.__dict__.get("min_value")

            elif coll_type == "Float":
                # details["max_value"] = coll.type.max_value
                # details["min_value"] = coll.type.min_value
                # details["decimal_places"] = coll.type.decimal_places
                # details["max_digit"] = coll.type.max_digit
                details["max_value"] = coll.type.__dict__.get("max_value")
                details["min_value"] = coll.type.__dict__.get("min_value")
                details["decimal_places"] = coll.type.__dict__.get("decimal_places")
                details["max_digit"] = coll.type.__dict__.get("max_digit")

            if len(list(coll.foreign_keys)) > 0:
                details.update(
                    {
                        "type": "foreignkey",
                        "reference": list(coll.foreign_keys)[0].target_fullname.split(
                            "."
                        )[0],
                    }
                )
            columns[coll.name] = details

        return columns


class Table(BaseTableMixin, Base):
    __abstract__ = True  # Prevents this class from being used to create tables
    objects = Manager()

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
        index=True,
    )
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    @property
    async def __json__(self):
        data = {}
        relational_fields = [rel.key for rel in self.__mapper__.relationships]
        for key, value in self.__dict__.items():
            if not key.startswith("_"):
                if isinstance(value, datetime):
                    value = value.isoformat()
                elif key in relational_fields:
                    if isinstance(value, list):
                        value = [await v.__json__ for v in value]
                    else:
                        value = None if value is None else await value.__json__
                elif isinstance(getattr(self.__class__, key).type, sqlalchemy.Enum):
                    if value is not None:
                        value = value.value
                    else:
                        value = None
                data[key] = value
        return data

    @classmethod
    def _add_to_class(self, key, method):
        setattr(self, key, method)


async def add_relationships(depth=None):
    depth = depth or 1
    models = {cls.__tablename__: cls for cls in Table.__subclasses__()}
    for cls in models.values():
        for column in cls.__foreignkeys__():
            foreign_key = list(column.foreign_keys)[0]
            related_table_name = foreign_key.column.table.name
            related_model = models.get(related_table_name)
            if related_model:
                # Avoid creating a backref that leads to recursion
                backref_name = cls.__name__.lower() + "_" + column.name
                if not hasattr(related_model, backref_name):
                    setattr(
                        cls,
                        column.name,
                        relationship(
                            related_model,
                            lazy="joined",  # Consider using "select" or "deferred"
                            join_depth=depth,
                            foreign_keys=[column],
                            backref=backref_name,
                        ),
                    )
                else:
                    setattr(
                        cls,
                        column.name,
                        relationship(
                            related_model,
                            lazy="select",
                            join_depth=depth,
                            foreign_keys=[column],
                        ),
                    )
