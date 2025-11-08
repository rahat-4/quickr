"""
Title: Add unique constraint validation
Author: Mainul Islam Rahat
Datetime: 09-10-2024 09:00 am
dependencies: 
"""

from .fields import Field
from utils.exceptions.validation import ValidationError


class MetaModel(type):
    def __new__(self, name, bases, attrs):
        cls = super().__new__(self, name, bases, attrs)
        fields = {}
        for field_name, attr in attrs.items():
            if isinstance(attr, Field):
                attr.__model__ = cls
                attr.name = field_name
                fields[field_name] = attr
        meta = attrs.get("Meta", type("Meta", (), {}))
        meta.fields = fields
        meta.name = name
        cls._meta = meta
        return cls


class Model(metaclass=MetaModel):

    def __init__(self, **kwargs):
        self.__raw_data = kwargs
        for key, value in kwargs.items():
            if key in self._meta.fields:
                setattr(self, key, value)
                self.__raw_data[key] = value
        self.errors = {}
        self.validated_data = {}

    async def __check_unique(
        self, unique_fields, partial=False, instance=None, table=None
    ):
        data = await table.objects.find() if table else None

        if hasattr(table, "__table_args__") and data.results:
            unique_constraint_list = [
                constraint._pending_colargs for constraint in table.__table_args__
            ]

            unique_list = []
            if unique_constraint_list and self.validated_data:
                for unique_constraints in unique_constraint_list:
                    for constraint in unique_constraints:
                        unique_list.append(
                            {
                                constraint: {
                                    "filter": "exact",
                                    "value": self.validated_data[constraint],
                                }
                            }
                        )

                if unique_list:
                    get_table = await table.objects.find_one(unique_list)

                    if get_table:
                        for name in unique_constraints:
                            if name in self.errors:
                                continue
                            if name in self.validated_data:
                                self.errors[name] = [
                                    f"Value {self.validated_data[name]} already exists."
                                ]

        for name in unique_fields:
            if name in self.errors:
                continue
            obj = table.objects.find(
                {name: {"filter": "exact", "value": self.validated_data[name]}}
            )
            if partial:
                obj = obj.exclude({"id": {"filter": "exact", "value": instance.id}})

            if await obj.exists():
                self.errors[name] = [
                    f"Value {self.validated_data[name]} already exists"
                ]

    async def __check_validation_kwargs(self, partial, instance, table):
        if partial:
            if table is None:
                raise ValueError("table is required for partial validation")
            if instance is None:
                raise ValueError("instance is required for partial validation")
            if not isinstance(instance, table):
                raise ValueError("instance is not an instance of table")
            instance = await table.objects.find_one(
                {"id": {"filter": "exact", "value": instance.id}}
            )
            if instance is None:
                raise ValueError("Record not found.")
            return instance

    async def check_foreign_keys(self, partial=False, instance=None, table=None):
        from database.table import Table

        if table:
            for name, column in table._columns().items():
                if column["nullable"] and name not in self.validated_data:
                    continue
                if column["type"] == "foreignkey":
                    if name in self.errors:
                        continue
                    if name in self.validated_data:
                        target_model = Table._get_table(column["reference"])
                        get_instance = await target_model.objects.find_one(
                            {
                                "id": {
                                    "filter": "exact",
                                    "value": self.validated_data[name],
                                }
                            }
                        )
                        if get_instance is None:
                            self.errors[name] = [
                                f"Value {self.validated_data[name]} does not exist"
                            ]

    async def validate(self, partial=False, instance=None, table=None):
        instance = await self.__check_validation_kwargs(partial, instance, table)
        if instance:
            instance_dict = await instance.__json__
        self.errors = {}
        self.validated_data = {}
        unknown_fields = set(self.__raw_data.keys()) - set(self._meta.fields.keys())
        for field_name in unknown_fields:
            self.errors[field_name] = [f"This field is unknown"]
        unique_fields = []
        for name, field in self._meta.fields.items():
            try:
                if partial and name not in self.__dict__:
                    continue
                if partial and self.__dict__[name] == instance_dict.get(name):
                    continue
                validated_data = await field.validate(
                    self.__dict__.get(name, None),
                    partial,
                    present=name in self.__dict__,
                )
                if validated_data is not None:
                    self.validated_data[name] = validated_data
            except ValidationError as e:
                self.errors[name] = e.errors
            if field.unique:
                unique_fields.append(name)
        await self.__check_unique(unique_fields, partial, instance, table)
        await self.check_foreign_keys(partial, instance, table)
        return not self.errors
