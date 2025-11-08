import re
from typing import List, Dict, Any


class Logic:
    def __init__(
        self,
        id: int,
        logical_operator: str,
        field_id: int,
        value: str,
        name: str,
        created_at: str,
        updated_at: str,
        field: Dict[str, Any] = None,
    ):
        self.id = id
        self.logical_operator = logical_operator
        self.field_id = field_id
        self.value = value
        self.name = name
        self.created_at = created_at
        self.updated_at = updated_at

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "logical_operator": self.logical_operator,
            "field_id": self.field_id,
            "value": self.value,
            "name": self.name,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


class Group:
    def __init__(
        self,
        id: int,
        name: str,
        operator: str,
        created_at: str,
        updated_at: str,
        logic: List[Dict[str, Any]],
        child_groups: List[Dict[str, Any]],
    ):
        self.id = id
        self.name = name
        self.operator = operator
        self.created_at = created_at
        self.updated_at = updated_at
        self.logic = [Logic(**item) for item in logic]
        self.child_groups = [
            Group(
                **{
                    **item,
                    "logic": item["logic"],
                    "child_groups": item.get("child_groups", []),
                }
            )
            for item in child_groups
        ]

    async def format_group(self) -> Dict[str, Any]:
        # Format the current group
        formatted_group = {
            "id": self.id,
            "created_at": self.created_at,
            "name": self.name,
            "condition": self.operator,
            "rules": [logic.to_dict() for logic in self.logic],
        }

        # If there are child groups, format them recursively
        for child in self.child_groups:
            formatted_group["rules"].append(await child.format_group())

        return formatted_group


async def format_data(data: Dict[str, Any]) -> Dict[str, Any]:

    if not data:
        return []

    if isinstance(data, list):
        return [await format_data(item) for item in data]

    main_group = Group(
        id=data["id"],
        name=data["name"],
        operator=data["operator"],
        created_at=data["created_at"],
        updated_at=data["updated_at"],
        logic=data.get("logic", []),
        child_groups=data.get("child_groups", []),
    )
    return await main_group.format_group()


# Running the async function
# async def main():
#     formatted_output = await format_data(data)
#     print(formatted_output)


# # Execute the async main function
# asyncio.run(main())


class FilteringFormatter:
    @staticmethod
    async def process_group(group):
        """
        Recursively process groups and logic to create dynamic filtering structures.
        """
        result = {}
        condition = group.get("operator")

        # Initialize result list based on the group operator
        result[condition] = []

        # Combine logic and child_groups into a single list of rules
        rules = group.get("logic", []) + group.get("child_groups", [])

        for rule in rules:
            if "operator" in rule:
                # Nested group detected, process it recursively
                nested_result = await FilteringFormatter.process_group(rule)
                result[condition].append(nested_result)
            else:
                # Process individual rules
                processed_rule = await FilteringFormatter.process_rule(rule)
                result[condition].append(processed_rule)

        return result

    @staticmethod
    async def process_rule(rule):
        """
        Process a single rule and generate a dynamic filtering structure.
        """
        # Handle potential missing 'field' or 'data' gracefully
        field = rule.get("field", {})
        data = rule.get("data", {})

        key = field.get(
            "name", "unknown_field"
        )  # Default to 'unknown_field' if missing
        filter_value = data.get("value", None)

        # Logging for debugging purposes
        print(f"Processing rule: field -> {key}, value -> {filter_value}")

        if filter_value is None:
            print(f"Skipping rule: {rule} due to missing value")
            return {}  # Return an empty result if value is missing

        return {
            key: {
                "filter": rule.get(
                    "logical_operator", "exact"
                ).lower(),  # Fallback to 'exact'
                "value": filter_value,
            }
        }


# Initialize formatter
filter_formater = FilteringFormatter()


class Normalizer:
    async def normalize(self, data):
        def _flatten(d, parent_key=""):
            items = {}
            if isinstance(d, list):
                # If it's a list, iterate through and normalize each item
                for index, item in enumerate(d):
                    new_key = f"{parent_key}[{index}]"
                    items.update(_flatten(item, new_key))
            elif isinstance(d, dict):
                # Iterate through each key-value pair in the dictionary
                for key, value in d.items():
                    new_key = f"{parent_key}.{key}" if parent_key else key
                    items.update(_flatten(value, new_key))
            else:
                # If it's neither a dict nor a list, it is a base value
                items[parent_key] = d
            return items

        normalized_data = _flatten(data)
        return normalized_data


normalize = Normalizer()


class DataReplacer:
    def __init__(
        self, normalized_data: List[Dict[str, Any]], formatted_data: Dict[str, Any]
    ):
        self.normalized_data = normalized_data
        self.formatted_data = formatted_data

    async def fetch_value(self, path: str) -> Any:
        # Use regex to extract the keys like 'step_1[0].name' or 'step_2.id'
        step_match = re.match(r"(step_\d+)\[(\d+)\]\.(\w+)", path)
        single_step_match = re.match(r"(step_\d+)\.(\w+)", path)

        if step_match:
            step, index, key = step_match.groups()
            index = int(index)
            for entry in self.normalized_data:
                if f"{step}[{index}].{key}" in entry:
                    return entry[f"{step}[{index}].{key}"]
        elif single_step_match:
            step, key = single_step_match.groups()
            for entry in self.normalized_data:
                if f"{step}.{key}" in entry:
                    return entry[f"{step}.{key}"]

        return None

    async def replace_macros(self, data: Any) -> Any:
        if isinstance(data, dict):
            return {
                key: await self.replace_macros(value) for key, value in data.items()
            }
        elif isinstance(data, list):
            return [await self.replace_macros(item) for item in data]
        elif isinstance(data, str):
            # Check if the string contains a macro and replace it with actual value
            macro_match = re.search(r"\{\{(.+?)\}\}", data)
            if macro_match:
                path = macro_match.group(1)
                value = await self.fetch_value(path)
                if value is not None:
                    return value
            return data
        else:
            return data

    async def format_data(self) -> Dict[str, Any]:
        # Start replacing macros in formatted_data
        return await self.replace_macros(self.formatted_data)
