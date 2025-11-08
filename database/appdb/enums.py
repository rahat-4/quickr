"""
Title: Add enums
Author: Mainul Islam Rahat
Datetime: 22-09-2024 01:00 pm
dependencies: 
"""

import enum


class ValueType(enum.Enum):
    Text = "Text"
    Integer = "Integer"
    Float = "Float"
    Boolean = "Boolean"


class ParamType(enum.Enum):
    Headers = "Headers"
    Query = "Query"


class Value:

    def __init__(self, value):
        self.value = value


class FieldType(enum.Enum):
    String = Value("String")
    Text = Value("Text")
    Boolean = Value("Boolean")
    DateTime = Value("DateTime")
    Date = Value("Date")
    Json = Value("JSON")
    Jsonb = Value("JSON")
    Integer = Value("Integer")
    Float = Value("Float")
    Array = Value("List")
    Relation = Value("Relation")
    Time = Value("Time")

    @property
    def value(self):
        return self._value_.value


class NumberType(enum.Enum):
    Integer = "Integer"
    Float = "Float"


class OnDeleteType(enum.Enum):
    CASCADE = "CASCADE"
    SET_DEFAULT = "SET DEFAULT"
    SET_NULL = "SET NULL"
    RESTRICT = "RESTRICT"
    NO_ACTION = "NO ACTION"


class RelationType(enum.Enum):
    OneToOne = "OneToOne"
    ManyToMany = "ManyToMany"
    OneToMany = "OneToMany"


class DialectType(enum.Enum):
    postgresql = "postgresql"
    mysql = "mysql"
    # sqlite = "sqlite"


class MethodType(enum.Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
