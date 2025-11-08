"""
Title: Add function to validate field
Author: Mainul Islam Rahat
Datetime: 01-10-2024 01:00 pm
dependencies: 
"""

from sqlalchemy import ForeignKey, types

from datetime import datetime

from typing import Dict, Tuple

from database.table.base import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    Integer,
    JSON,
    List,
    String,
    Text,
    Time,
)

from ..enums import FieldType
from ..models import Model


async def validate_field(field_data: dict) -> Tuple[str, Dict[str, Column]]:
    """
    Validates and generates a SQLAlchemy Column based on the provided field data.

    Args:
        field_data (dict): A dictionary containing field details like name, type, and attributes.

    Returns:
        Tuple[str, Dict[str, Column]]: The name of the model and a dictionary with the field name as the key
        and the generated SQLAlchemy Column as the value.
    """
    field_name = field_data.get("name")
    field_type_str = field_data.get("field_type")

    # Validate field type
    try:
        field_type = FieldType[field_type_str].value
    except KeyError:
        raise ValueError(f"Invalid field type: {field_type_str}")

    # Handle array types
    if field_data.get("array"):
        return await create_list_field(field_data)

    # Handle Relation fields
    if field_type == "Relation":
        return await validate_relation_field(field_data)

    # Get the field type implementation
    field_type_impl = await get_field_type_impl(field_type, field_data)

    # Column attributes
    column_args = {
        "nullable": field_data.get("required", False),
        "unique": field_data.get("unique", False),
        "default": field_data.get("default", None),
    }

    # Special attributes handling
    await apply_special_attributes(field_type, column_args, field_data)

    # Dynamically create column with valid attributes
    column = Column(field_type_impl, **column_args)
    return column


async def get_field_type_impl(field_type: str, field_data: dict) -> Column:
    """
    Returns the appropriate SQLAlchemy type based on field type.

    Args:
        field_type (str): The type of the field.
        field_data (dict): Additional attributes of the field.

    Returns:
        Column: The appropriate SQLAlchemy Column type for the field.
    """
    if field_type == "String":
        min_length = field_data.get("min_length", 0)
        max_length = field_data.get("max_length", 255)
        suffix = field_data.get("suffix", "")
        prefix = field_data.get("prefix", "")

        field_type_impl = String(
            max_length=max_length,
            min_length=min_length,
            suffix=suffix,
            prefix=prefix,
        )
        return field_type_impl
    elif field_type == "Text":
        min_length = field_data.get("min_length", 0)
        max_length = field_data.get("max_length", 0)
        suffix = field_data.get("suffix", "")
        prefix = field_data.get("prefix", "")

        field_type_impl = Text(
            max_length=max_length,
            min_length=min_length,
            suffix=suffix,
            prefix=prefix,
        )
        return field_type_impl
    elif field_type == "Boolean":
        return Boolean()
    elif field_type == "Integer":
        min_value = field_data.get("min_value", 0)
        max_value = field_data.get("max_value", 0)
        field_type_impl = Integer(max_value=max_value, min_value=min_value)
        return field_type_impl
    elif field_type == "Float":
        min_value = field_data.get("min_value", 0)
        max_value = field_data.get("max_value", 0)
        decimal_places = field_data.get("decimal_places", 2)
        field_type_impl = Float(
            max_value=max_value, min_value=min_value, decimal_places=decimal_places
        )
        return field_type_impl
    elif field_type == "DateTime":
        return DateTime(timezone=field_data.get("timezone", "utc"))
    elif field_type == "Date":
        return Date()
    elif field_type == "Time":
        return Time()
    elif field_type == "JSON":
        return JSON()
    else:
        raise ValueError(f"Unsupported field type: {field_type}")


async def validate_relation_field(field_data: dict) -> Tuple[str, Dict[str, Column]]:
    """
    Handles relation fields (e.g., ForeignKey, ManyToMany).

    Args:
        field_data (dict): A dictionary containing relation field details.

    Returns:
        Tuple[str, Dict[str, Column]]: The name of the model and a dictionary with the relation field.
    """
    required_keys = ["referred_model_id", "on_delete", "relation_type", "model_id"]
    for key in required_keys:
        if not field_data.get(key):
            raise ValueError(f"{key} is required for Relation field")

    model = await get_model(field_data["model_id"])
    referred_model = await get_model(field_data["referred_model_id"])

    if field_data["relation_type"] == "ManyToMany":
        return await handle_many_to_many_relation(
            model, referred_model, field_data["name"]
        )
    else:
        column = Column(
            Integer,
            ForeignKey(
                f"{referred_model.name.lower()}.id", ondelete=field_data["on_delete"]
            ),
            nullable=field_data.get("required", False),
        )

        return column


async def apply_special_attributes(
    field_type: str, column_args: dict, field_data: dict
) -> None:
    """
    Handles special attributes like auto_now, auto_now_added.

    Args:
        field_type (str): The type of the field.
        column_args (dict): Column arguments to apply special attributes to.
        field_data (dict): Field attributes data.
    """
    if field_data.get("auto_now"):
        column_args["default"] = datetime.utcnow
        column_args["onupdate"] = datetime.utcnow
    elif field_data.get("auto_now_added"):
        column_args["default"] = datetime.utcnow


async def get_model(model_id: str) -> Model:
    """
    Helper function to retrieve a model by ID.

    Args:
        model_id (str): The ID of the model to retrieve.

    Returns:
        Model: The model with the specified ID.
    """
    model = await Model.objects.find_one({"id": {"filter": "exact", "value": model_id}})
    if not model:
        raise ValueError(f"Model with id {model_id} not found.")
    return model


async def handle_many_to_many_relation(
    model, referred_model, field_name
) -> Tuple[str, Dict[str, Column]]:
    """
    Handles the creation of ManyToMany relation fields.

    Args:
        model: The model that the ManyToMany field belongs to.
        referred_model: The referred model in the relation.

    Returns:
        Tuple[str, Dict[str, Column]]: The intermediate model name and a dictionary of fields.
    """
    from .model_manager import ModelManager

    model_name = (
        f"{model.name.lower()}_{referred_model.name.lower()}_{field_name.lower()}s"
    )
    manager = ModelManager()
    await manager.create_model(model.database_id, model_name)

    field_one_name = f"{model.name.lower()}_id"
    column_1 = Column(Integer, ForeignKey(f"{model.name.lower()}.id"), primary_key=True)

    field_two_name = f"{referred_model.name.lower()}_id"
    column_2 = Column(
        Integer, ForeignKey(f"{referred_model.name.lower()}.id"), primary_key=True
    )

    fields = {
        field_one_name: column_1,
        field_two_name: column_2,
    }

    return model_name, fields


async def create_list_field(field_data: dict) -> Tuple[str, Column]:
    """
    Handles list/array type fields.

    Args:
        field_data (dict): A dictionary containing field details.

    Returns:
        Tuple[str, Column]: The model name and the SQLAlchemy List type column.
    """
    item_type = field_data.get("field_type")
    min_item = field_data.get("min_size", 0)
    max_item = field_data.get("max_size", 0)
    model_id = field_data.get("model_id", None)

    if not model_id:
        raise ValueError("Model ID is required for List field")

    model = await get_model(model_id)

    SQLALCHEMY_TYPE_MAP = {
        "String": types.String,
        "Text": types.Text,
        "Boolean": types.Boolean,
        "DateTime": types.DateTime,
        "Date": types.Date,
        "Json": types.JSON,
        "JsonB": types.JSON,
        "Integer": types.Integer,
        "Float": types.Float,
        "Time": types.Time,
    }

    if isinstance(item_type, str):
        if item_type in SQLALCHEMY_TYPE_MAP:
            item_type = SQLALCHEMY_TYPE_MAP[item_type]
        else:
            raise ValueError(f"Unsupported SQLAlchemy type: {item_type}")
    else:
        item_type = item_type or types.String

    field_type_impl = List(item_type=item_type, min_item=min_item, max_item=max_item)

    column = Column(field_type_impl)

    return column
