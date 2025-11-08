from sqlalchemy import types, Column, ARRAY
from sqlalchemy.exc import ArgumentError
import re, pytz
import inspect
from core.dv import Model
from datetime import datetime
import json


class Column(Column):
    def __init__(self, *args, nullable=False, default=None, unique=False, **kwargs):
        self.default = default
        if unique:
            default = None
            self.default = None
            nullable = False
            self.nullable = False
        super().__init__(
            *args, nullable=nullable, default=default, unique=unique, **kwargs
        )


class Text(types.TypeDecorator):
    impl = types.Text

    def __init__(
        self,
        max_length=0,
        min_length=0,
        suffix="",
        prefix="",
        *args,
        **kwargs,
    ):
        self.max_length = max_length
        self.min_length = min_length
        self.suffix = suffix
        self.prefix = prefix
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """
        Validates the Text format before binding it to the parameter
        """
        if value is None:
            return value

        if not isinstance(value, str):
            raise ArgumentError(f"Invalid data type.")

        if self.max_length and len(value) > self.max_length:
            raise ArgumentError(f"Value ({value}) is too big.")

        if self.min_length and len(value) < self.min_length:
            raise ArgumentError(f"Value ({value}) is too small.")

        return value

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database
        """
        return value

    def copy(self, **kwargs):
        return Text(max_length=self.max_length, min_length=self.min_length)


class String(types.TypeDecorator):
    impl = types.String

    def __init__(
        self, max_length=0, min_length=0, suffix="", prefix="", *args, **kwargs
    ):
        self.max_length = max_length
        self.min_length = min_length
        if self.max_length > 255:
            raise ArgumentError(
                f"Max length must be less than or equal to 255. ({self.max_length})"
            )
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """
        Validates the String format before binding it to the parameter
        """
        if value is None:
            return value

        if not isinstance(value, str):
            raise ArgumentError(f"Invalid data type.")

        if self.max_length and len(value) > self.max_length:
            raise ArgumentError(f"Value ({value}) is too big.")

        if self.min_length and len(value) < self.min_length:
            raise ArgumentError(f"Value ({value}) is too small.")

        return value

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database
        """
        return value

    def copy(self, **kwargs):
        return String(max_length=self.max_length, min_length=self.min_length)


class Boolean(types.TypeDecorator):
    impl = types.Boolean
    __true_value__ = ["t", "true", 1, True]
    __false_value__ = ["f", "false", 0, False]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        if value is None:
            return None

        if (
            isinstance(value, str) and value.lower() in self.__true_value__
        ) or value in self.__true_value__:
            return True
        elif (
            isinstance(value, str) and value.lower() in self.__false_value__
        ) or value in self.__false_value__:
            return False
        else:
            raise ArgumentError("Invalid data type.")

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database
        """
        return value

    def copy(self, **kwargs):
        return Boolean()


class Integer(types.TypeDecorator):
    impl = types.Integer

    def __init__(
        self, *args, max_value=0, min_value=0, default=None, nullable=False, **kwargs
    ):
        self.min_value = min_value
        self.max_value = max_value
        self.default = default
        self.nullable = nullable
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """
        Validates the Integer format before binding it to the parameter
        """
        if value is None:
            return value
        if isinstance(value, bool):
            raise ArgumentError("Invalid data type.")
        try:
            value = int(value)
        except:
            raise ArgumentError("Invalid data type.")
        if self.max_value and value > self.max_value:
            raise ArgumentError(f"Value ({value}) is too big.")

        if self.min_value and value < self.min_value:
            raise ArgumentError(f"Value ({value}) is too small.")

        return value

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database
        """
        return value

    def copy(self, **kwargs):
        return Integer(
            max_value=self.max_value,
            min_value=self.min_value,
            default=self.default,
            nullable=self.nullable,
        )


class Float(types.TypeDecorator):
    impl = types.Float

    def __init__(
        self, max_value=0, min_value=0, decimal_places=2, max_digit=0, *args, **kwargs
    ):
        self.min_value = min_value
        self.max_value = max_value
        self.max_digit = max_value
        self.decimal_places = decimal_places
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """
        Validates the Float format before binding it to the parameter
        """
        if value is None:
            return value

        try:
            value = float(value)
            value = round(value, self.decimal_places)
        except:
            raise ArgumentError("Invalid data type.")

        if self.max_digit and len(str(value).split(".")[1]) > self.max_digit:
            raise ArgumentError(f"Value ({value}) is too big.")

        if self.max_value and value > self.max_length:
            raise ArgumentError(f"Value ({value}) is too big.")

        if self.min_value and value < self.min_value:
            raise ArgumentError(f"Value ({value}) is too small.")

        return value

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database
        """
        return value

    def copy(self, **kwargs):
        return Float(max_value=self.max_value, min_value=self.min_value)


class DateTime(types.TypeDecorator):
    impl = types.DateTime

    def __init__(self, timezone="utc", *args, **kwargs):
        self.timezone = timezone
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """
        Validates the DatetTime format before binding it to the parameter
        """
        if value is None:
            return value
        # try:
        #     value = datetime(value)
        # except:
        #     raise ArgumentError("Invalid data type.")
        # print("data -------------> ", value)
        # # if not isinstance(value, datetime.datetime):
        # #     raise ArgumentError("Invalid data type.")
        # value = value.replace(tzinfo=pytz.timezone(self.timezone))
        return value

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database
        """
        return value

    def copy(self, **kwargs):
        return DateTime(timezone=self.timezone)


class Date(types.TypeDecorator):
    impl = types.Date

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """
        Validates the Date format before binding it to the parameter
        """
        if value is None:
            return value
        if not isinstance(value, datetime.date):
            raise ArgumentError("Invalid data type.")
        return value

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database
        """
        return value

    def copy(self, **kwargs):
        return Date()


class Time(types.TypeDecorator):
    impl = types.Time

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """
        Validates the Time format before binding it to the parameter
        """
        if value is None:
            return value
        if not isinstance(value, datetime.time):
            raise ArgumentError("Invalid data type.")
        return value

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database
        """
        return value

    def copy(self, **kwargs):
        return Time()


class JSON(types.TypeDecorator):
    impl = types.JSON

    def __init__(self, reference=None, *args, **kwargs):
        # self.reference = reference
        # if self.reference is not None:
        #     if not inspect.isclass(reference) or not issubclass(reference, Model):
        #         raise ValueError("Reference must be a subclass of Model.")
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """
        Validates the JSON format before binding it to the parameter
        """
        if value is None:
            return value
        if not isinstance(value, dict):
            raise ArgumentError("Invalid data type.")
        return value

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database
        """
        return value

    def copy(self, **kwargs):
        return JSON()


"""
Title: Custom field types for SQLAlchemy
Author: Shabrina Shara
Datetime: 01-10-2024 7:57 AM
dependencies: 
"""


class Email(types.TypeDecorator):
    impl = types.String

    def __init__(self, max_length=255, min_length=0, *args, **kwargs):
        self.max_length = max_length
        self.min_length = min_length
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """
        Validates the Email format before binding it to the parameter
        """
        if value is None:
            return value

        value = value.strip()

        if not isinstance(value, str):
            raise ArgumentError("Invalid data type. Expected a string.")

        if self.max_length and len(value) > self.max_length:
            raise ArgumentError(
                f"Email ({value}) is too long. Maximum length is {self.max_length}."
            )

        if self.min_length and len(value) < self.min_length:
            raise ArgumentError(
                f"Email ({value}) is too short. Minimum length is {self.min_length}."
            )

        # Email validation regex pattern
        email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_regex, value):
            raise ArgumentError(f"Invalid email format: {value}")

        return value

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database
        """
        return value

    def copy(self, **kwargs):
        return Email(max_length=self.max_length, min_length=self.min_length)


class Password(types.TypeDecorator):
    impl = types.String

    def __init__(
        self,
        min_length=8,
        max_length=128,
        require_uppercase=True,
        require_lowercase=True,
        require_digits=True,
        require_special=True,
        *args,
        **kwargs,
    ):
        self.min_length = min_length
        self.max_length = max_length
        self.require_uppercase = require_uppercase
        self.require_lowercase = require_lowercase
        self.require_digits = require_digits
        self.require_special = require_special
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """
        Validates the Password format before binding it to the parameter
        """
        if value is None:
            return value

        value = value.strip()

        if not isinstance(value, str):
            raise ArgumentError("Invalid data type. Expected a string.")

        if len(value) < self.min_length:
            raise ArgumentError(
                f"Password is too short. Minimum length is {self.min_length}."
            )

        if len(value) > self.max_length:
            raise ArgumentError(
                f"Password is too long. Maximum length is {self.max_length}."
            )

        if self.require_uppercase and not re.search(r"[A-Z]", value):
            raise ArgumentError("Password must contain at least one uppercase letter.")

        if self.require_lowercase and not re.search(r"[a-z]", value):
            raise ArgumentError("Password must contain at least one lowercase letter.")

        if self.require_digits and not re.search(r"\d", value):
            raise ArgumentError("Password must contain at least one digit.")

        if self.require_special and not re.search(r"[\W_]", value):
            raise ArgumentError("Password must contain at least one special character.")

        return value

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database
        """
        return value

    def copy(self, **kwargs):
        return Password(
            min_length=self.min_length,
            max_length=self.max_length,
            require_uppercase=self.require_uppercase,
            require_lowercase=self.require_lowercase,
            require_digits=self.require_digits,
            require_special=self.require_special,
        )


class List(types.TypeDecorator):
    impl = None

    def __init__(self, item_type=None, min_item=0, max_item=0, *args, **kwargs):
        self.item_type = item_type
        self.min_item = min_item
        self.max_item = max_item
        super().__init__(*args, **kwargs)

    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(ARRAY(self.item_type))

    def process_bind_param(self, value, dialect):
        """
        Validates the List format before binding it to the parameter
        """
        if value is None:
            return value

        if not isinstance(value, list):
            raise ArgumentError(
                f"Invalid data type. Expected a list, got {type(value)}."
            )

        if self.min_item and len(value) < self.min_item:
            raise ArgumentError(f"List has too few elements (minimum {self.min_item}).")

        if self.max_item and len(value) > self.max_item:
            raise ArgumentError(
                f"List has too many elements (maximum {self.max_item})."
            )

        if self.item_type:
            for item in value:
                if not isinstance(item, self.item_type):
                    raise ArgumentError(
                        f"Invalid item type in list. Expected {self.item_type}, got {type(item)}."
                    )

        # Serialize the list to a JSON string
        return json.dumps(value)

    def process_result_value(self, value, dialect):
        """
        Process the list value after retrieval from the database.
        """
        if value is None:
            return value

        # Deserialize the JSON string back to a list
        return json.loads(value)

    def copy(self, **kwargs):
        return List(
            item_type=self.item_type, min_item=self.min_item, max_item=self.max_item
        )

    def coerce_compared_value(self, op, value):
        return self.impl.coerce_compared_value(op, value)


class URL(types.TypeDecorator):
    impl = types.String

    def __init__(self, max_length=2048, min_length=0, *args, **kwargs):
        self.max_length = max_length
        self.min_length = min_length
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """
        Validates the URL format before binding it to the parameter.
        """
        if value is None:
            return value

        value = value.strip()

        if not isinstance(value, str):
            raise ArgumentError("Invalid data type. Expected a string.")

        if self.max_length and len(value) > self.max_length:
            raise ArgumentError(
                f"URL ({value}) is too long. Maximum length is {self.max_length}."
            )

        if self.min_length and len(value) < self.min_length:
            raise ArgumentError(
                f"URL ({value}) is too short. Minimum length is {self.min_length}."
            )

        # URL validation regex pattern
        url_regex = r"^(https?://)?(www\.)?([a-zA-Z0-9-]+\.)+[a-zA-Z]{2,6}(/.*)?$"
        if not re.match(url_regex, value):
            raise ArgumentError(f"Invalid URL format: {value}")

        return value

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database.
        """
        return value

    def copy(self, **kwargs):
        return URL(max_length=self.max_length, min_length=self.min_length)


class Phone(types.TypeDecorator):
    impl = types.String

    def __init__(
        self, country_code=None, max_length=15, min_length=10, *args, **kwargs
    ):
        self.country_code = country_code
        self.max_length = max_length
        self.min_length = min_length
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value, dialect):
        """
        Validates the Phone format before binding it to the parameter.
        """
        if value is None:
            return value

        value = value.strip()

        if not isinstance(value, str):
            raise ArgumentError("Invalid data type. Expected a string.")

        if self.max_length and len(value) > self.max_length:
            raise ArgumentError(
                f"Phone number ({value}) is too long. Maximum length is {self.max_length}."
            )

        if self.min_length and len(value) < self.min_length:
            raise ArgumentError(
                f"Phone number ({value}) is too short. Minimum length is {self.min_length}."
            )

        phone_regex = r"^\+?[1-9]\d{1,14}$"

        if not re.match(phone_regex, value):
            raise ArgumentError(f"Invalid phone number format: {value}")

        if self.country_code:
            expected_country_code = f"+{self.country_code}"
            if not value.startswith(expected_country_code):
                raise ArgumentError(
                    f"Phone number must start with the country code {expected_country_code}."
                )

        return value

    def process_result_value(self, value, dialect):
        """
        Process the value after retrieval from the database.
        """
        return value

    def copy(self, **kwargs):
        return Phone(
            country_code=self.country_code,
            max_length=self.max_length,
            min_length=self.min_length,
        )
