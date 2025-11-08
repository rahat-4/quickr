import re, json
from utils.exceptions.validation import ValidationError
from .validators import *
import copy
import bcrypt


class Field:
    def __init__(
        self,
        name: str = None,
        nullable: bool = False,
        unique: bool = False,
        default: str = None,
        # required: bool = True,
        validators: list = [],
        **kwargs,
    ):
        self.name = name
        self.nullable = nullable
        self.unique = unique
        self.default = default
        # self.required = True if unique else required
        self.validators = validators

    def _strip_value(self, value):
        """Helper method to strip leading and trailing whitespace from a string value."""
        return value.strip() if isinstance(value, str) else value

    def check_name(self):
        pattern = r"^[a-zA-Z_][a-zA-Z0-9_]*$"
        if not re.match(pattern, self.name):
            raise ValueError(f"{self.name}: Invalid field name.")

    def __repr__(self):
        return f"{self.name}(nullable={self.nullable}, unique={self.unique}, default={self.default})"

    async def run_validators(self, value, errors):
        for validator in self.validators:
            try:
                validator(value)
            except ValueError as e:
                errors.append(str(e))
        return value, errors

    # async def validate(self, value, partial=False, present=False):
    #     errors = []
    #     value = self._strip_value(value)

    #     if not partial:
    #         if not present and not self.nullable:
    #             if self.required and not self.default:
    #                 errors.append("This field is required.")
    #             elif self.default:
    #                 value = self.default
    #         else:
    #             if value is None:
    #                 if not self.nullable:
    #                     if self.default is None:
    #                         errors.append("This field cannot be null.")
    #                     else:
    #                         value = self.default

    #         # if not self.nullable and value is None:
    #         #     raise ValidationError(["This field cannot be null."])

    #     return await self.run_validators(value, errors)

    async def validate(self, value, partial=False, present=False):
        errors = []
        value = self._strip_value(value)

        if not partial:
            if not present:
                if self.default:
                    value = self.default
                elif not self.nullable:
                    raise ValidationError(["This field is required."])
            else:
                if value is None:
                    value = self.default
            if not self.nullable and value is None:
                raise ValidationError(["This field cannot be null."])
        else:
            if value is None:
                value = self.default
            if not self.nullable and value is None:
                errors.append("This field cannot be null.")

        # Validate the value with custom validators.
        value, errors = await self.run_validators(value, errors)
        return value, errors


class String(Field):
    def __init__(self, max_length=None, min_length=None, choices=None, **kwargs):
        self.max_length = max_length
        self.min_length = min_length
        self.choices = choices or []
        if self.choices:
            self.choice_validator = ChoiceValidator(self.choices)
        super().__init__(**kwargs)

    async def validate(self, value: str, partial=False, present=False):
        validated_data, errors = await super().validate(
            value, partial=partial, present=present
        )
        if validated_data is None:
            if errors:
                raise ValidationError(errors)
            return None

        # validated_data = str(validated_data)

        if not isinstance(validated_data, str):
            errors.append("Value must be a string.")
        else:
            if self.max_length and len(validated_data) > self.max_length:
                errors.append(
                    f"Value '{validated_data}' is too long (max {self.max_length})."
                )

            if self.min_length and len(validated_data) < self.min_length:
                errors.append(
                    f"Value '{validated_data}' is too short (min {self.min_length})."
                )

        if self.choices:
            try:
                self.choice_validator(validated_data)
            except ValueError as e:
                errors.append(str(e))

        if errors:
            raise ValidationError(errors)

        return validated_data


class Boolean(Field):
    async def validate(self, value: bool, partial=False, present=False):
        validated_data, errors = await super().validate(
            value, partial=partial, present=present
        )
        if validated_data is None:
            if errors:
                raise ValidationError(errors)
            return None
        elif not isinstance(validated_data, bool):
            errors.append("Invalid data type")
        if errors:
            raise ValidationError(errors)
        return validated_data


class Integer(Field):
    def __init__(self, max_value=None, min_value=None, **kwargs):
        self.max = max_value
        self.min = min_value
        super().__init__(**kwargs)

    async def validate(self, value: int, partial=False, present=False):
        validated_data, errors = await super().validate(
            value, partial=partial, present=present
        )
        if validated_data is None:
            if errors:
                raise ValidationError(errors)
            return None
        if not isinstance(validated_data, int):
            errors.append("Invalid data type")
        else:
            if self.max and validated_data > self.max:
                errors.extend(["Value is too big."])
            if self.min and validated_data < self.min:
                errors.extend(["Value is too short."])
        if errors:
            raise ValidationError(errors)
        return validated_data


class Float(Field):
    def __init__(self, max_digit=None, decimal_places=None, **kwargs):
        self.decimal_places = decimal_places
        self.max_digit = max_digit
        super().__init__(**kwargs)

    async def validate(self, value: float, partial=False, present=False):
        errors = []
        validated_data, field_errors = await super().validate(
            value, partial=partial, present=present
        )
        errors.extend(field_errors)

        if validated_data is None:
            if errors:
                raise ValidationError(errors)
            return None

        try:
            validated_data = float(value)
            integer_part, decimal_part = str(validated_data).split(".")

            total_digits = len(integer_part) + len(decimal_part)

            if self.max_digit is not None and total_digits > self.max_digit:
                errors.append(
                    f"Value exceeds the maximum allowed digits: {self.max_digit}."
                )

            if (
                self.decimal_places is not None
                and len(decimal_part) > self.decimal_places
            ):
                errors.append(
                    f"Value exceeds the allowed decimal places: {self.decimal_places}."
                )

        except ValueError:
            errors.append("Invalid data")

        if errors:
            raise ValidationError(errors)

        return validated_data


class Embedded(Field):
    def __init__(self, reference, **kwargs):
        from ...dv import Model

        if not issubclass(reference, Model):
            raise ValueError("Reference must be a subclass of Model.")
        self.reference = reference
        super().__init__(**kwargs)

    async def validate(self, value, partial=False, present=False):
        validated_data, errors = await super().validate(
            value, partial=partial, present=present
        )
        if validated_data is None:
            if errors:
                raise ValidationError(errors)
            return None
        ref_model = self.reference
        model = ref_model(**validated_data)
        await model.validate()
        if model.errors:
            raise ValidationError(model.errors)
        return model.validated_data


"""
Title: Data validator
Author: Shabrina Shara
Datetime: 23-09-2024 11:45 AM
dependencies: 
"""

class List(String):
    def __init__(self, field, min_item=None, max_item=None, unique_item=False, **kwargs):
        super().__init__(**kwargs)
        self.field = field
        self.min_item = min_item
        self.max_item = max_item
        self.unique_item = unique_item

    async def validate(self, value, partial=False, present=False):
        validated_data = []
        errors = []

        if not isinstance(value, list):
            errors.append("Must be a list.")
        else:
            if self.min_item is not None and len(value) < self.min_item:
                errors.append(f"Must contain at least {self.min_item} items.")

            if self.max_item is not None and len(value) > self.max_item:
                errors.append(f"Must contain at most {self.max_item} items.")

            if self.unique_item and len(value) != len(set(value)):
                errors.append("Items must be unique.")

            for index, item in enumerate(value):
                try:
                    validated_item = await super().validate(item,partial=partial, present=present)

                    validated_data.append(validated_item)
                except ValueError as error:
                    errors.append(f"Error in item {index}: {str(error)}")

        if errors:
            raise ValidationError(errors)

        return validated_data


class Enum(Field):
    def __init__(self, choices, *args, **kwargs):
        self.choices = choices
        super(Enum, self).__init__(*args, **kwargs)

    async def validate(self, value, partial=False, present=False):
        errors = []
        validated_data, field_errors = await super().validate(
            value, partial=partial, present=present
        )
        errors.extend(field_errors)

        if validated_data is None:
            if errors:
                raise ValidationError(errors)
            return None

        if validated_data not in self.choices:
            errors.append(f"Value must be one of {self.choices}")
        if errors:
            raise ValidationError(errors)
        return validated_data


class EmailField(String):
    def __init__(self, *args, blacklist_domain=None, whitelist_domain=None, **kwargs):
        super(EmailField, self).__init__(*args, **kwargs)
        self.blacklist_domain = blacklist_domain or []
        self.whitelist_domain = whitelist_domain or []
        self.validator = EmailValidator(self.blacklist_domain, self.whitelist_domain)

    async def validate(self, value, partial=False, present=False):
        validated_data = await super(EmailField, self).validate(value, partial=partial, present=present)

        if validated_data is None:
            return None  

        try:
            self.validator(validated_data)
        except ValueError as e:
            raise ValidationError([str(e)])  

        return validated_data  



class UrlField(String):
    """
    A field that represents a URL, with optional domain validation.

    Attributes:
        blacklist_domain (list): A list of domains that are not allowed.
        whitelist_domain (list): A list of domains that are allowed.
    """

    def __init__(self, *args, blacklist_domain=None, whitelist_domain=None, **kwargs):
        super(UrlField, self).__init__(*args, **kwargs)
        self.blacklist_domain = blacklist_domain or []
        self.whitelist_domain = whitelist_domain or []
        self.validator = UrlValidator(self.blacklist_domain, self.whitelist_domain)

    async def validate(self, value, partial=False, present=False):
        validated_data = await super(UrlField, self).validate(value, partial=partial, present=present)
        
        if validated_data is None:
            return None  

        try:
            self.validator(validated_data)  
        except ValueError as e:
            raise ValidationError([str(e)])  

        return validated_data 



class Json(Field):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    async def validate(self, value, partial=False, present=False):
        validated_data, errors = await super().validate(
            value, partial=partial, present=present
        )
        if validated_data is None:
            if errors:
                raise ValidationError(errors)
            return None
        if not isinstance(validated_data, dict):
            errors.append("Invalid JSON format.")
        if errors:
            raise ValidationError(errors)
        return validated_data


class Number(Field):
    def __init__(self, min_value=None, max_value=None, **kwargs):
        """
        Initializes a NumberField.

        Args:
            min_value (int, optional): Minimum allowable value for the field.
            max_value (int, optional): Maximum allowable value for the field.
            **kwargs: Additional arguments passed to the Field base class.
        """
        self.min_value = min_value
        self.max_value = max_value
        super().__init__(**kwargs)

    async def validate(self, value, partial=False, present=False):
        result = await super().validate(value, partial=partial, present=present)

        if result is None:
            return

        validated_data, errors = result

        if errors:
            raise ValidationError(errors)

        try:
            validated_data = float(validated_data)
        except (TypeError, ValueError):
            errors.append("Invalid number format.")
            raise ValidationError(errors)

        if self.min_value is not None and validated_data < self.min_value:
            errors.append(f"Value must be at least {self.min_value}.")

        if self.max_value is not None and validated_data > self.max_value:
            errors.append(f"Value must be at most {self.max_value}.")

        if errors:
            raise ValidationError(errors)

        return validated_data


class DateTime(Field):
    def __init__(
        self,
        created=False,
        updated=False,
        timezone=False,
        only_time=False,
        not_past=False,
        not_future=False,
        **kwargs,
    ):
        self.timezone = timezone
        self.time_only = only_time
        self.not_past = not_past
        self.not_future = not_future
        super().__init__(**kwargs)

    async def validate(self, value, partial=False, present=False):
        validated_data, errors = await super().validate(
            value, partial=partial, present=present
        )

        if isinstance(validated_data, str):
            validated_data = validated_data.strip()

        try:
            DateTimeValidator(
                timezone=self.timezone,
                time_only=self.time_only,
                not_past=self.not_past,
                not_future=self.not_future,
            )(validated_data)
        except ValueError as e:
            errors.append(str(e))

        for validator in self.validators:
            try:
                validator(validated_data)
            except ValueError as e:
                errors.append(str(e))

        if errors:
            raise ValidationError(errors)

        return validated_data


class Date(Field):
    def __init__(
        self,
        created=False,
        updated=False,
        only_date=True,
        not_past=False,
        not_future=False,
        formats=None,
        **kwargs,
    ):
        self.date_only = only_date
        self.not_past = not_past
        self.not_future = not_future
        self.formats = formats or ["%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y"]
        super().__init__(**kwargs)

    async def validate(self, value, partial=False, present=False):
        errors = []

        if isinstance(value, str):
            value = value.strip()

        try:
            DateTimeValidator(
                date_only=self.date_only,
                not_past=self.not_past,
                not_future=self.not_future,
                formats=self.formats,
            )(value)
        except ValueError as e:
            errors.append(str(e))

        for validator in self.validators:
            try:
                validator(value)
            except ValueError as e:
                errors.append(str(e))

        if errors:
            raise ValidationError(errors)

        return value


class PhoneField(Field):
    def __init__(
        self,
        min_length=None,
        max_length=None,
        country_code=None,
        nullable=False,
        **kwargs,
    ):
        self._min_length = min_length
        self._max_length = max_length
        self.country_code = country_code
        self.validator = PhoneNumberValidator(country_code, min_length, max_length)
        self.validators = [self.validator]

        super().__init__(**kwargs)

    async def validate(self, value, partial=False, present=False):
        validated_data, errors = await super().validate(
            value, partial=partial, present=present
        )

        if validated_data is None:
            return validated_data

        if not isinstance(validated_data, str):
            errors.append("Phone number must be a valid string.")
            raise ValidationError(errors)

        try:
            self.validator(validated_data)
        except ValueError as e:
            errors.append(str(e))

        if errors:
            raise ValidationError(errors)

        return validated_data


class PasswordField(String):
    def __init__(
        self,
        min_length=8,
        max_length=128,
        require_uppercase=True,
        require_lowercase=True,
        require_numbers=True,
        require_special=True,
        hash_password=True,
        **kwargs,
    ):
        self.password_validator = PasswordValidator(
            min_length=min_length,
            max_length=max_length,
            require_uppercase=require_uppercase,
            require_lowercase=require_lowercase,
            require_numbers=require_numbers,
            require_special=require_special,
        )
        self.hash_password = hash_password

        self.validators = [self.password_validator]

        super().__init__(min_length=min_length, max_length=max_length, **kwargs)

    def make_hash_password(raw_password):
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(raw_password.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    async def validate(self, value, partial=False, present=False):

        validated_data = await super().validate(value, partial=partial, present=present)

        if validated_data is None:
            return None

        errors = []
        try:
            self.password_validator(validated_data)
        except ValueError as e:
            errors.extend(e.args)

        if errors:
            raise ValidationError(errors)

        if self.hash_password:
            validated_data = self.make_hash_password(validated_data)

        return validated_data
