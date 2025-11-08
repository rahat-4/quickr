import pytest
from utils.exceptions.validation import ValidationError
from core.dv import fields
from datetime import datetime, timedelta


"""
Title: Test case for field validation
Author: Shabrina Shara
Datetime: 25-09-2024 7:24 AM
dependencies: 
"""


# for EmailField
@pytest.mark.asyncio
async def test_email_valid():
    email_field = fields.EmailField(
        nullable=False, blacklist_domain=["example.com"], whitelist_domain=["valid.com"]
    )
    input_email = "test@valid.com"

    validated_email = await email_field.validate(input_email, present=True)
    assert isinstance(validated_email, str)


@pytest.mark.asyncio
async def test_email_invalid():
    email_field = fields.EmailField(
        nullable=False, blacklist_domain=["example.com"], whitelist_domain=["valid.com"]
    )
    input_email = "test@example.com"

    with pytest.raises(ValidationError) as exc_info:
        await email_field.validate(input_email, present=True)

    assert input_email in (exc_info.value.errors)


# for PhoneField
@pytest.mark.asyncio
async def test_phone_valid():
    phone_field = fields.PhoneField(
        country_code="+1", min_length=10, max_length=15, nullable=False
    )
    input_phone = "+12345678900"

    validated_phone = await phone_field.validate(input_phone, present=True)
    assert validated_phone == input_phone


@pytest.mark.asyncio
async def test_phone_invalid():
    phone_field = fields.PhoneField(
        country_code="+1", min_length=10, max_length=15, nullable=False
    )
    input_phone = "+12345678967890456"

    with pytest.raises(ValidationError) as exc_info:
        await phone_field.validate(input_phone, present=True)

    assert input_phone in (exc_info.value.errors)


# for String
@pytest.mark.asyncio
async def test_string_valid():
    string_field = fields.String(
        max_length=5, min_length=2, nullable=False, choices=["Alice", "Bob", "Charlie"]
    )
    input_string = "Alice"

    validated_string = await string_field.validate(input_string, present=True)
    assert validated_string == input_string


@pytest.mark.asyncio
async def test_string_invalid():
    string_field = fields.String(
        max_length=7, nullable=False, choices=["Alice", "Bob", "Charlie"]
    )
    input_string = "Alices"

    with pytest.raises(ValidationError) as exc_info:
        await string_field.validate(input_string, present=True)

    assert input_string in (exc_info.value.errors)


# for NumberField
@pytest.mark.asyncio
async def test_number_valid():
    number_field = fields.Number(min_value=18, max_value=65, nullable=False)
    input_number = 20

    validated_number = await number_field.validate(input_number, present=True)
    assert validated_number == input_number


@pytest.mark.asyncio
async def test_number_invalid():
    number_field = fields.Number(min_value=5, max_value=10, nullable=False)
    input_number = 18

    with pytest.raises(ValidationError) as exc_info:
        await number_field.validate(input_number, present=True)

    assert input_number in (exc_info.value.errors)


@pytest.mark.asyncio
async def test_number_invalid_format():
    number_field = fields.Number(nullable=False)
    input_number = "not_a_number"

    with pytest.raises(ValidationError) as exc_info:
        await number_field.validate(input_number, present=True)

    assert input_number in exc_info.value.errors


# for BooleanField
@pytest.mark.asyncio
async def test_boolean_valid():
    boolean_field = fields.Boolean(nullable=False)
    input_boolean = True

    validated_boolean = await boolean_field.validate(input_boolean, present=True)
    assert validated_boolean == input_boolean


@pytest.mark.asyncio
async def test_boolean_invalid():
    boolean_field = fields.Boolean(nullable=False)
    input_boolean = "falsee"

    with pytest.raises(ValidationError) as exc_info:
        await boolean_field.validate(input_boolean, present=True)

    assert input_boolean in (exc_info.value.errors)


# for IntegerField
@pytest.mark.asyncio
async def test_integer_valid():
    integer_field = fields.Integer(min=5, max=100, nullable=False)
    input_integer = 50

    validated_integer = await integer_field.validate(input_integer, present=True)
    assert validated_integer == input_integer


@pytest.mark.asyncio
async def test_integer_invalid():
    integer_field = fields.Integer(min_value=5, max_value=100, nullable=False)
    input_integer = 101

    with pytest.raises(ValidationError) as exc_info:
        await integer_field.validate(input_integer, present=True)

    assert input_integer in (exc_info.value.errors)


# for FloatField
@pytest.mark.asyncio
async def test_float_valid():
    float_field = fields.Float(max_digit=5, decimal_places=2, nullable=False)
    input_float = 123.45

    validated_float = await float_field.validate(input_float, present=True)
    assert validated_float == input_float


@pytest.mark.asyncio
async def test_float_invalid():
    float_field = fields.Float(max_digit=5, decimal_places=2, nullable=False)
    input_float = 123.456

    with pytest.raises(ValidationError) as exc_info:
        await float_field.validate(input_float, present=True)

    assert input_float in (exc_info.value.errors)



@pytest.mark.asyncio
async def test_list_valid():
    item_field = fields.String(max_length=10, min_length=1, nullable=False)  
    list_field = fields.List(field=item_field, min_item=2, max_item=5, unique_item=True)  
    input_list = ['Alice', 'Bob']  

    # Validate the list
    validated_list = await list_field.validate(input_list,present=True)
    print("Validated List:", validated_list)  




@pytest.mark.asyncio
async def test_list_ivalid():
    item_field = fields.String(max_length=10, min_length=1, nullable=False)  
    list_field = fields.List(field=item_field, min_item=2, max_item=5, unique_item=True)  
    input_list = ['1', '2','1', '2']

    with pytest.raises(ValidationError) as exc_info:
        await list_field.validate(input_list, present=True)

    assert input_list in (exc_info.value.errors)



@pytest.mark.asyncio
async def test_list_invalid():
    item_field = fields.String(max_length=10, nullable=False)
    list_field = fields.List(field=item_field, min_item=2, max_item=5, unique_item=True)
    input_list = ["Alice", "Alice", "Bob", "Alices", "Bob", "jon"]

    with pytest.raises(ValidationError) as exc_info:
        await list_field.validate(input_list, present=True)

    assert input_list in (exc_info.value.errors)


# for URLField
@pytest.mark.asyncio
async def test_url_valid():
    url_field = fields.UrlField(
        nullable=False, blacklist_domain=["bad.com"], whitelist_domain=["good.com"]
    )
    input_url = "http://good.com/resource"

    validated_url = await url_field.validate(input_url, present=True)
    assert validated_url == input_url


@pytest.mark.asyncio
async def test_url_invalid_blacklist():
    url_field = fields.UrlField(nullable=False, blacklist_domain=["bad.com"])
    input_url = "http://bad.com/resource"

    with pytest.raises(ValidationError) as exc_info:
        await url_field.validate(input_url, present=True)

    assert input_url in exc_info.value.errors


@pytest.mark.asyncio
async def test_url_invalid_whitelist():
    url_field = fields.UrlField(nullable=False, whitelist_domain=["good.com"])
    input_url = "http://bad.com/resource"

    with pytest.raises(ValidationError) as exc_info:
        await url_field.validate(input_url, present=True)

    assert input_url in exc_info.value.errors


# For DateTime fields
@pytest.mark.asyncio
async def test_datetime_valid():
    datetime_field = fields.DateTime(nullable=False)
    input_datetime = "1998-03-20T00:00:00"

    validated_datetime = await datetime_field.validate(input_datetime, present=True)
    assert validated_datetime == input_datetime


@pytest.mark.asyncio
async def test_datetime_not_past():
    datetime_field = fields.DateTime(nullable=False, not_past=True)
    input_datetime = "1998-03-20T00:00:00"

    with pytest.raises(ValidationError) as exc_info:
        await datetime_field.validate(input_datetime, present=True)

    assert input_datetime in exc_info.value.errors


@pytest.mark.asyncio
async def test_datetime_not_future():
    datetime_field = fields.DateTime(nullable=False, not_future=True)
    input_datetime = "2998-03-20T00:00:00"

    with pytest.raises(ValidationError) as exc_info:
        await datetime_field.validate(input_datetime, present=True)

    assert input_datetime in exc_info.value.errors


@pytest.mark.asyncio
async def test_datetime_only_date():
    datetime_field = fields.Date(nullable=False, only_date=True)
    input_date = "1998-03-20"

    validated_date = await datetime_field.validate(input_date, present=True)
    assert str(validated_date) == input_date


@pytest.mark.asyncio
async def test_invalid_only_date():
    datetime_field = fields.Date(nullable=False, only_date=True)
    input_datetime = "1998-03-20T00:00:00"

    with pytest.raises(ValidationError) as exc_info:
        await datetime_field.validate(input_datetime, present=True)

    assert input_datetime in (exc_info.value.errors)


@pytest.mark.asyncio
async def test_datetime_only_time():
    datetime_field = fields.DateTime(nullable=False, only_time=True)
    input_time = "12:30:45"

    validated_time = await datetime_field.validate(input_time, present=True)
    assert str(validated_time) == input_time


@pytest.mark.asyncio
async def test_invalid_only_time():
    datetime_field = fields.DateTime(nullable=False, only_time=True)
    input_datetime = "1998-03-20T00:00:00"

    with pytest.raises(ValidationError) as exc_info:
        await datetime_field.validate(input_datetime, present=True)

    assert input_datetime in (exc_info.value.errors)

