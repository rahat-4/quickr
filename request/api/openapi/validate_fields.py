from core.dv.fields import *
from sqlalchemy import ForeignKey
from core.dv.generator import DVGenerator
from core.dv import MetaModel
from database.table.base import declarative_base
from typing import Dict, Any, Type


async def generate_schema_from_model(
    model_class=None, payload=False, content_type="application/json"
):
    if model_class is None:
        return {
            "type": "object",
            "properties": {},
            "required": [],
        }

    properties = {}
    required_fields = []

    if isinstance(model_class, MetaModel):
        fields = model_class._meta.fields.items()
    else:
        generator = DVGenerator(model_class)
        generated_model = await generator.generate()
        if payload:
            fields = generated_model._meta.fields.items()
        else:
            fields = model_class._columns().items()

    for field_name, field in fields:
        openapi_type = await validate_field(field)
        properties[field_name] = openapi_type

        if getattr(field, "required", False):
            required_fields.append(field_name)

    base_schema = {
        "type": "object",
        "properties": properties,
        "required": required_fields,
    }
    return generate_content_specific_schema(base_schema, model_class, content_type)


def generate_content_specific_schema(
    base_schema: Dict[str, Any], model_class: Type, content_type: str
) -> Dict[str, Any]:
    match content_type:
        case "application/json":
            return base_schema

        case "application/xml":
            return {
                "type": "object",
                "properties": {
                    model_class.__name__: {
                        "type": "object",
                        "properties": base_schema["properties"],
                        "xml": {"name": model_class.__name__},
                    }
                },
                "xml": {"name": "root"},
            }

        case "multipart/form-data" | "application/x-www-form-urlencoded":
            form_schema = {
                "type": "object",
                "properties": {
                    property_name: {
                        **property_schema,
                        "in": "formData",
                    }
                    for property_name, property_schema in base_schema[
                        "properties"
                    ].items()
                },
            }
            if base_schema.get("required"):
                form_schema["required"] = base_schema["required"]

            return form_schema

        case "text/plain":
            return {
                "type": "string",
                "description": f"Plain text representation of {', '.join(base_schema['properties'].keys())}",
                "example": " | ".join(
                    f"{key}: {value.get('type', 'value')}"
                    for key, value in base_schema["properties"].items()
                ),
            }

        case _:
            raise ValueError(f"Unsupported content type: {content_type}")


def create_form_schema(schema, required_fields):
    form_schema = {"type": "object", "properties": {}}
    for property_name, property_schema in schema["properties"].items():
        form_schema["properties"][property_name] = property_schema.copy()
        form_schema["properties"][property_name]["in"] = "formData"

    if required_fields:
        form_schema["required"] = required_fields

    return form_schema


async def validate_field(field):
    if isinstance(field, PasswordField):
        openapi_type = {
            "type": "string",
            "format": "password",
            "minLength": field.__dict__.get("password_validator").min_length,
            "maxLength": field.__dict__.get("password_validator").max_length,
            "requireUppercase": field.__dict__.get(
                "password_validator"
            ).require_uppercase,
            "requireLowercase": field.__dict__.get(
                "password_validator"
            ).require_lowercase,
            "requireNumbers": field.__dict__.get("password_validator").require_numbers,
            "requireSpecial": field.__dict__.get("password_validator").require_special,
            # "example" : "SecureP@ssw0rd"
        }
    # openapi_type["example"] = "SecureP@ssw0rd"

    elif isinstance(field, String):
        openapi_type = {
            "type": "string",
            "maxLength": field.__dict__.get("max_length"),
            "minLength": field.__dict__.get("min_length"),
            # "example" : "string"
        }

    elif isinstance(field, PhoneField):
        openapi_type = {
            "type": "string",
            "format": "phone",
            "minLength": field.__dict__.get("_min_length"),
            "maxLength": field.__dict__.get("_max_length"),
            "countryCode": field.__dict__.get("country_code"),
            # "example" : "+88017********"
        }

    elif isinstance(field, Integer):
        openapi_type = {
            "type": "integer",
            "maxValue": field.__dict__.get("max_value"),
            "minValue": field.__dict__.get("min_value"),
        }

    elif isinstance(field, Number):
        openapi_type = {
            "type": "number",
            "maxValue": field.__dict__.get("max_value"),
            "minValue": field.__dict__.get("min_value"),
        }

    elif isinstance(field, Float):
        openapi_type = {
            "type": "number",
            "decimalPlaces": field.__dict__.get("decimal_places"),
            "maxDigit": field.__dict__.get("max_digit"),
        }

    elif isinstance(field, Boolean):
        openapi_type = {"type": "boolean"}

    elif isinstance(field, EmailField):
        openapi_type = {
            "type": "string",
            "format": "email",
            "blacklist_domain": field.__dict__.get("blacklist_domain"),
            "whitelist_domain": field.__dict__.get("whitelist_domain"),
        }

    elif isinstance(field, UrlField):
        openapi_type = {
            "type": "string",
            "format": "uri",
            "blacklist_domain": field.__dict__.get("blacklist_domain"),
            "whitelist_domain": field.__dict__.get("whitelist_domain"),
        }

    elif isinstance(field, Date):
        openapi_type = {
            "type": "string",
            "format": "date",
            "date_only": field.__dict__.get("date_only"),
            "not_past": field.__dict__.get("not_past"),
            "not_future": field.__dict__.get("not_future"),
            "formats": field.__dict__.get("formats"),
        }

    # elif isinstance(field, TimeField):
    #     openapi_type = {"type": "string", "format": "time"}

    # elif isinstance(field, DurationField):
    #     openapi_type = {"type": "string", "format": "duration"}

    elif isinstance(field, DateTime):
        openapi_type = {
            "type": "string",
            "format": "date-time",
            "timezone": field.__dict__.get("timezone"),
            "time_only": field.__dict__.get("only_time"),
            "not_past": field.__dict__.get("not_past"),
            "not_future": field.__dict__.get("not_future"),
        }

    elif isinstance(field, List):
        # openapi_type = {
        #     "type": "array",
        #     "items": {
        #         "type": "object",
        #         "oneOf": [{"type": "string"}, {"type": "integer"}],
        #     },
        # }
        openapi_type = {
            "type": "array",
            "items": await validate_field(field.field),  # Validate item type
            "minItems": field.__dict__.get("min_item"),
            "maxItems": field.__dict__.get("max_item"),
            "uniqueItems": field.__dict__.get("unique_item"),
        }

    # elif isinstance(field, GenericIPAddressField):
    #     openapi_type = {
    #         "type": "string",
    #         "format": "ipv4|ipv6",
    #     }

    # elif isinstance(field, UUIDField):
    #     openapi_type = {
    #         "type": "string",
    #         "format": "uuid",
    #         "description": "A unique identifier for the resource (UUID format)."
    #     }

    elif isinstance(field, Json):
        openapi_type = {
            "type": "object",
            "additionalProperties": True,
            # "example": {"key": "value"},
        }

    # elif isinstance(field, BinaryField):
    #     openapi_type = {"type": "string", "format": "binary"}

    # elif isinstance(field, UUIDField):
    #     openapi_type = {"type": "string", "format": "uuid"}

    # elif isinstance(field, (FileField, ImageField)):
    #     openapi_type = {"type": "string", "format": "binary"}

    elif isinstance(
        field,
        ForeignKey,
    ):
        openapi_type = {
            "type": "integer",
            "description": f"This is a related field representing the ID of a {field.target.name} object.",
        }

    # elif isinstance(field, OneToOneField):
    #     openapi_type = {
    #         "type": "integer",
    #         "description": f"This is a one-to-one related field representing the ID of a {field.related_model.__name__} object.",
    #     }

    # elif isinstance(field, ManyToManyField):
    #     openapi_type = {
    #         "type": "array",
    #         "items": {
    #             "type": "integer",
    #             "description": f"Array of IDs for related {field.related_model.__name__} objects.",
    #         },
    #     }
    # elif isinstance(field, ArrayField):
    #     openapi_type = {
    #         "type": "array",
    #         "items": get_field_type(
    #             field.base_field
    #         ),  # Ensure this function handles both int and str
    #     }

    elif isinstance(field, Enum):
        enum_values = list(field.choices)
        openapi_type = {
            "oneOf": [
                {
                    "type": "string",
                    "enum": [
                        str(choice) for choice in enum_values if isinstance(choice, str)
                    ],
                    "description": f"Must be one of: {', '.join(str(choice) for choice in enum_values if isinstance(choice, str))}",
                },
                {
                    "type": "integer",
                    "enum": [
                        choice for choice in enum_values if isinstance(choice, int)
                    ],
                    "description": f"Must be one of: {', '.join(map(str, enum_values))}",
                },
                {
                    "type": "boolean",
                    "enum": [True, False],
                    "description": "Must be true or false",
                },
            ]
        }

    elif isinstance(field, Embedded):
        embedded_schema = await generate_schema_from_model(field.reference)
        openapi_type = {
            "type": "object",
            "properties": embedded_schema["properties"],
            "required": embedded_schema["required"],
        }

        openapi_type["example"] = {
            "example_value" for key in embedded_schema["properties"].keys()
        }
    else:
        openapi_type = {"type": "string"}

    return openapi_type
