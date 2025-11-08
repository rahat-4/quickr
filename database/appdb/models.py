"""
Title: Add Choice, ChoiceValue, Model, Field, UniqueTogether class, Add unique constraint validation
Author: Mainul Islam Rahat
Datetime: 24-09-2024 01:00 pm
dependencies: 
"""

from sqlalchemy import *
from sqlalchemy.exc import IntegrityError

from ..table import Table as BaseTable
from ..table.base import Column
from datetime import datetime
from sqlalchemy.orm import relationship, backref
from .connector import basedb

from .enums import *
from ..table.fields import String, Text, Integer, Float, Boolean, JSON, Date, DateTime


class Database(BaseTable):
    __tablename__ = "database"
    __database__ = basedb

    name = Column(String(min_length=3), unique=True)
    description = Column(String, nullable=True)
    dialect = Column(Enum(DialectType))
    host = Column(String)
    port = Column(Integer)
    dbname = Column(String(min_length=2))
    username = Column(String)
    password = Column(String)


class Choice(BaseTable):
    __tablename__ = "choice"
    __database__ = basedb

    name = Column(
        String(length=100),
        nullable=False,
        unique=True,
    )
    label = Column(String(length=100))
    description = Column(Text, nullable=True)
    value_type = Column(Enum(ValueType))


class ChoiceValue(BaseTable):
    __tablename__ = "choice_value"
    __database__ = basedb

    value = Column(String(length=100))
    label = Column(String(length=100))

    # Relationship Keys
    choice_id = Column(Integer, ForeignKey("choice.id", ondelete="CASCADE"))

    # relationship configuration
    choice = relationship("Choice", backref="values", foreign_keys=[choice_id])

    __table_args__ = (
        UniqueConstraint(
            "choice_id", "value", "label", name="unique_choice_value_label"
        ),
    )


# Defining a secondary table for Many-to-Many relationship
unique_together_fields = Table(
    "unique_together_fields",
    BaseTable.metadata,
    Column("unique_together_id", ForeignKey("unique_together.id"), primary_key=True),
    Column("field_id", ForeignKey("field.id"), primary_key=True),
)


class Model(BaseTable):
    __tablename__ = "model"
    __database__ = basedb

    name = Column(
        String(length=100),
        nullable=False,
        unique=True,
    )
    description = Column(Text, nullable=True)
    singleton = Column(Boolean, default=False)
    permission = Column(Boolean, default=False)
    public = Column(Boolean, default=False)
    other_info = Column(JSON, nullable=True)
    is_payload = Column(Boolean, default=False, nullable=True)
    is_generated = Column(Boolean, default=False, nullable=True)

    # Relationship Keys
    database_id = Column(Integer, ForeignKey("database.id"))

    # Relationship configuration
    database = relationship("Database", backref="models", foreign_keys=[database_id])


class Field(BaseTable):
    __tablename__ = "field"
    __database__ = basedb

    name = Column(String)
    description = Column(Text, nullable=True)
    field_type = Column(Enum(FieldType))
    hint = Column(Text, nullable=True)
    min_length = Column(Integer, default=0, nullable=True)
    max_length = Column(Integer, default=0, nullable=True)
    number_type = Column(Enum(NumberType), nullable=True)
    on_delete = Column(Enum(OnDeleteType), nullable=True)
    relation_type = Column(Enum(RelationType), nullable=True)
    related_name = Column(String, nullable=True)
    decimal_places = Column(Integer, default=2, nullable=True)
    min_value = Column(Integer, default=0, nullable=True)
    max_value = Column(Integer, default=0, nullable=True)
    suffix = Column(String, nullable=True)
    prefix = Column(String, nullable=True)
    conditional = Column(Boolean, default=False)
    required = Column(Boolean, default=False)
    unique = Column(Boolean, default=False)
    auto_now = Column(Boolean, default=False, nullable=True)
    auto_now_added = Column(Boolean, default=False, nullable=True)
    auto_increment = Column(Boolean, default=False, nullable=True)
    array = Column(Boolean, default=False)
    min_size = Column(Integer, default=0, nullable=True)
    max_size = Column(Integer, default=0, nullable=True)
    required_error = Column(Text, nullable=True)
    min_error = Column(Text, nullable=True)
    max_error = Column(Text, nullable=True)
    default = Column(Text, nullable=True)
    ip_protocol = Column(String, nullable=True)
    other_info = Column(JSON, nullable=True)
    fe_column = Column(JSON, nullable=True)
    fe_form = Column(JSON, nullable=True)
    lock = Column(Boolean, default=False)
    primary = Column(Boolean, default=False, nullable=True)
    is_generated = Column(Boolean, default=False, nullable=True)

    # Relationship Keys
    model_id = Column(Integer, ForeignKey("model.id", ondelete="CASCADE"))
    choice_id = Column(Integer, ForeignKey("choice.id"), nullable=True)
    referred_model_id = Column(Integer, ForeignKey("model.id"), nullable=True)

    # Relationships config
    model = relationship(
        "Model", backref="fields", foreign_keys=[model_id], lazy="joined"
    )
    choice = relationship("Choice", backref="choice_fields", foreign_keys=[choice_id])
    referred_model = relationship(
        "Model",
        backref=backref("referred_fields", cascade="all, delete-orphan"),
        foreign_keys=[referred_model_id],
    )

    __table_args__ = (UniqueConstraint("model_id", "name", name="_model_name_uc"),)


class UniqueTogether(BaseTable):
    __tablename__ = "unique_together"
    __database__ = basedb

    # Relationship Keys
    model_id = Column(Integer, ForeignKey("model.id", ondelete="CASCADE"))

    # Relationships config
    model = relationship("Model", backref="unique_togethers", foreign_keys=[model_id])

    def __str__(self):
        return f"ID: {self.id} - {self.model_id}"


class Endpoint(BaseTable):
    __tablename__ = "endpoint"
    __database__ = basedb

    path = Column(String)
    method = Column(Enum(MethodType))

    # Relationship Keys
    payload_id = Column(
        Integer, ForeignKey("model.id", ondelete="SET NULL"), nullable=True
    )
    payload = relationship(
        "Model", foreign_keys=[payload_id], backref="endpoints", lazy="joined"
    )

    __table_args__ = (UniqueConstraint("path", "method", name="_path_method_uc"),)


class ApiParam(BaseTable):
    __tablename__ = "api_param"
    __database__ = basedb

    name = Column(String)
    description = Column(Text, nullable=True)
    required = Column(Boolean, default=False)
    value_type = Column(Enum(ValueType))
    location = Column(Enum(ParamType))
    api_id = Column(Integer, ForeignKey("endpoint.id", ondelete="CASCADE"))

    params = relationship(
        "Endpoint",
        backref=backref("params", cascade="all, delete-orphan"),
        foreign_keys=[api_id],
    )

    def __str__(self):
        return f"ID: {self.id} - {self.api_id}"
