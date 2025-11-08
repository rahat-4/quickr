from enum import Enum


class LogicalOperator(Enum):
    EXACT = "EXACT"
    IEXACT = "IEXACT"
    CONTAINS = "CONTAINS"
    ICONTAINS = "ICONTAINS"
    IN = "IN"
    EQUALS = "EQUALS"
    NOT_EQUALS = "NOT_EQUALS"
    # GREATER_THAN = "GREATER_THAN"
    # LESS_THAN = "LESS_THAN"
    # GREATER_THAN_OR_EQUAL = "GREATER_THAN_OR_EQUAL"
    # LESS_THAN_OR_EQUAL = "LESS_THAN_OR_EQUAL"


class ConditionType(Enum):
    AND = "AND"
    OR = "OR"


class QueryRowsSortType(Enum):
    ASC = "Ascending"
    DESC = "Descending"
    NONE = "None"


class StepStatus(Enum):
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    FAILED = "Failed"


class ResponseType(Enum):
    EXISTS = "exists"
    COUNT = "count"
    VALUE_LISTS = "value_lists"
    VALUES = "values"
    AVERAGE = "average"
    FIRST = "first"
    LAST = "last"
    ALL = "all"
