from . import config
from datetime import datetime
from typing import List, Union, Any, Dict
import re

'''
Title: 
Author: Shabrina Shara
Datetime: 07-10-2024 1:33 PM
dependencies: 
'''

class Logical:

    @config(inp_type=list[str | datetime| int| float], out_type=bool)
    def exact(self, inp: List[Union[str, datetime, int, float]], conf, *args, **kwargs) -> bool:
        """
        Checks if all items in the input list exactly match the first item in the list.
        """
        if not inp:
            raise ValueError("Input list cannot be empty")

        pattern = inp[0]  

        if not isinstance(pattern, (str, datetime, int, float)):
            raise ValueError("Items in the list must be of type string, datetime, or numeric (int/float)")

        for item in inp:
            if isinstance(item, str) and isinstance(pattern, str):
                if item != pattern:
                    return False

            elif isinstance(item, datetime) and isinstance(pattern, datetime):
                if item != pattern:
                    return False

            elif isinstance(item, (int, float)) and isinstance(pattern, (int, float)):
                if item != pattern:
                    return False

            else:
                return False

        return True

    
    @config(inp_type=list[str | datetime| int| float], out_type=bool)
    def not_exact(self, inp: List[Union[str, datetime, int, float]], conf, *args, **kwargs) -> bool:
        """
        Checks if each item in the input list does not exactly match the first item in the list.
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        reference = inp[0] 

        if not isinstance(reference, (str, datetime, int, float)):
            raise ValueError("Items in the list must be of type string, datetime, or numeric (int/float)")

        item = inp[1]  

        if isinstance(item, str) and isinstance(reference, str):
            return item != reference

        elif isinstance(item, datetime) and isinstance(reference, datetime):
            return item != reference

        elif isinstance(item, (int, float)) and isinstance(reference, (int, float)):
            return item != reference

        else:
            return False

    @config(inp_type=list[str | datetime| int| float], out_type=bool)
    def lt(self, inp: List[Union[int, float, str]], conf, *args, **kwargs) -> bool:
        """
        Checks if the first item in the input list is less than the second item.
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        def parse_datetime(date_str: str) -> datetime:
            try:
                return datetime.fromisoformat(date_str.replace("Z", "+00:00"))  
            except ValueError:
                raise ValueError(f"Invalid datetime string: {date_str}")

        def parse_item(item):
            if isinstance(item, str):
                return parse_datetime(item)
            return item

        first = parse_item(inp[0])  
        second = parse_item(inp[1])  

        if not isinstance(first, (int, float, datetime)) or not isinstance(second, (int, float, datetime)):
            raise ValueError("Both items in the list must be of type int, float, or datetime")

        return first < second


    @config(inp_type=list[str | datetime| int| float], out_type=bool)
    def lte(self, inp: List[Union[int, float, str, datetime]], conf, *args, **kwargs) -> bool:
        """
        Checks if the first item in the input list is less than or equal to the second item.
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        def parse_datetime(date_str: str) -> datetime:
            try:
                return datetime.fromisoformat(date_str.replace("Z", "+00:00"))  
            except ValueError:
                raise ValueError(f"Invalid datetime string: {date_str}")

        def parse_item(item):
            if isinstance(item, str):
                return parse_datetime(item)
            return item

        first = parse_item(inp[0])  
        second = parse_item(inp[1])  

        if not isinstance(first, (int, float, datetime)) or not isinstance(second, (int, float, datetime)):
            raise ValueError("Both items in the list must be of type int, float, or datetime")

        return first <= second


    @config(inp_type=list[str | datetime| int| float], out_type=bool)
    def gt(self, inp: List[Union[int, float, str, datetime]], conf, *args, **kwargs) -> bool:
        """
        Checks if the first item in the input list is greater than the second item.
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        def parse_datetime(date_str: str) -> datetime:
            try:
                return datetime.fromisoformat(date_str.replace("Z", "+00:00"))  
            except ValueError:
                raise ValueError(f"Invalid datetime string: {date_str}")

        def parse_item(item):
            if isinstance(item, str):
                return parse_datetime(item)
            return item

        first = parse_item(inp[0])  
        second = parse_item(inp[1])  

        if not isinstance(first, (int, float, datetime)) or not isinstance(second, (int, float, datetime)):
            raise ValueError("Both items in the list must be of type int, float, or datetime")

        return first > second

    @config(inp_type=list[str | datetime| int| float], out_type=bool)
    def gte(self, inp: List[Union[int, float, str, datetime]], conf, *args, **kwargs) -> bool:
        """
        Checks if the first item in the input list is greater than or equal to the second item.
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        def parse_datetime(date_str: str) -> datetime:
            try:
                return datetime.fromisoformat(date_str.replace("Z", "+00:00"))  
            except ValueError:
                raise ValueError(f"Invalid datetime string: {date_str}")

        def parse_item(item):
            if isinstance(item, str):
                return parse_datetime(item)
            return item

        first = parse_item(inp[0])  
        second = parse_item(inp[1])  

        if not isinstance(first, (int, float, datetime)) or not isinstance(second, (int, float, datetime)):
            raise ValueError("Both items in the list must be of type int, float, or datetime")

        return first >= second

    @config(inp_type=object, out_type=bool)
    def isnull(self, inp, conf, *args, **kwargs):
        """
        Checks if the input value is NULL.
        """
        return inp is None

    @config(inp_type=object, out_type=bool)
    def is_notnull(self, inp, conf, *args, **kwargs):
        """
        Checks if the input value is NOT NULL.
        """
        return inp is not None

    @config(inp_type=object, out_type=bool)
    def isFalse(self, inp, conf, *args, **kwargs):
        """
        Checks if the input value is False.
        """
        return inp is False

    @config(inp_type=object, out_type=bool)
    def isTruth(self, inp, conf, *args, **kwargs):
        """
        Checks if the input value is True.
        """
        return inp is True


    @config(inp_type=list[str | datetime| int| float], out_type=bool)
    def range(self, inp: List[Union[int, float, str, datetime]],conf, *args, **kwargs) -> bool:
        """
        Checks if the first item in the input list is within the range specified by the second and third items.
        """
        if len(inp) != 3:
            raise ValueError("Input list must contain exactly three items")

        def parse_datetime(date_str: str) -> datetime:
            try:
                return datetime.fromisoformat(date_str.replace("Z", "+00:00"))  
            except ValueError:
                raise ValueError(f"Invalid datetime string: {date_str}")

        def parse_item(item):
            if isinstance(item, str):
                return parse_datetime(item)
            return item

        value = parse_item(inp[0]) 
        lower_bound = parse_item(inp[1])  
        upper_bound = parse_item(inp[2])  

        if not isinstance(value, (int, float, datetime)) or not isinstance(lower_bound, (int, float, datetime)) or not isinstance(upper_bound, (int, float, datetime)):
            raise ValueError("All items in the list must be of type int, float, or datetime")

        return lower_bound <= value <= upper_bound
    


    @config(inp_type=list[str | int], out_type=bool)
    def lengthEqual(self, inp: List[Union[str, int]], conf, *args, **kwargs) -> bool:
        """
        Checks if the length of the input string equals a specific value.
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        if not isinstance(inp[0], str):
            raise ValueError("The first item in the list must be a string")

        if not isinstance(inp[1], int) or inp[1] < 0:
            raise ValueError("The second item in the list must be a non-negative integer")

        string = inp[0]
        length = inp[1]

        return len(string) == length
    
    @config(inp_type=list[str], out_type=bool)
    def icontains(self, inp: List[Union[str, str]], conf, *args, **kwargs) -> bool:
        """
        Checks if the first string contains the second string (case-insensitive).
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        if not isinstance(inp[0], str):
            raise ValueError("The first item in the list must be a string")

        if not isinstance(inp[1], str):
            raise ValueError("The second item in the list must be a string")

        string = inp[0]
        substring = inp[1]

        return substring.lower() in string.lower()

    @config(inp_type=list[str], out_type=bool)
    def contains(self, inp: List[Union[str, str]], conf, *args, **kwargs) -> bool:
        """
        Checks if the first string contains the second string (case-sensitive).
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        if not isinstance(inp[0], str):
            raise ValueError("The first item in the list must be a string")

        if not isinstance(inp[1], str):
            raise ValueError("The second item in the list must be a string")

        string = inp[0]
        substring = inp[1]

        return substring in string
    


    @config(inp_type=list[str], out_type=bool)
    def startswith(self, inp: List[Union[str, str]], conf, *args, **kwargs) -> bool:
        """
        Checks if the first string starts with the specified prefix (case-sensitive).
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        if not isinstance(inp[0], str):
            raise ValueError("The first item in the list must be a string")

        if not isinstance(inp[1], str):
            raise ValueError("The second item in the list must be a string")

        string = inp[0]
        prefix = inp[1]

        return string.startswith(prefix)

    @config(inp_type=list[str], out_type=bool)
    def endswith(self, inp: List[Union[str, str]], conf, *args, **kwargs) -> bool:
        """
        Checks if the first string ends with the specified suffix (case-sensitive).
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        if not isinstance(inp[0], str):
            raise ValueError("The first item in the list must be a string")

        if not isinstance(inp[1], str):
            raise ValueError("The second item in the list must be a string")

        string = inp[0]
        suffix = inp[1]

        return string.endswith(suffix)

    @config(inp_type=list[str], out_type=bool)
    def regex(self, inp: List[Union[str, str]], conf, *args, **kwargs) -> bool:
        """
        Checks if the first string matches the specified regular expression (case-sensitive).
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        if not isinstance(inp[0], str):
            raise ValueError("The first item in the list must be a string")

        if not isinstance(inp[1], str):
            raise ValueError("The second item in the list must be a string")

        string = inp[0]
        pattern = inp[1]

        try:
            return bool(re.match(pattern, string))
        except re.error:
            raise ValueError("Invalid regular expression pattern")

    @config(inp_type=list[str], out_type=bool)
    def in_list(self, inp: List[Union[str, List[str]]], conf, *args, **kwargs) -> bool:
        """
        Checks if the first item is present in the list of values (case-sensitive).
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        if not isinstance(inp[0], str):
            raise ValueError("The first item in the list must be a string")

        if not isinstance(inp[1], list) or not all(isinstance(item, str) for item in inp[1]):
            raise ValueError("The second item in the list must be a list of strings")

        value = inp[0]
        values_list = inp[1]

        return value in values_list
    

    @config(inp_type=dict[str, Any], out_type=bool)
    def hasOwn(self, inp: List[Union[Dict[str, Any], str]], *args, **kwargs) -> bool:
        """
        Checks if an object has a specified property.
        """
        '''Example:
            Input:
            {
                "name": "Logical.hasOwn",
                "inp": [{"name": "Alice", "age": 30}, "age"]
            }
            
            Output:
            true'''
        
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items: the object and the property name")

        obj = inp[0]
        property_name = inp[1]

        if not isinstance(obj, dict):
            raise ValueError("The first item in the list must be a dictionary")
        
        if not isinstance(property_name, str):
            raise ValueError("The second item in the list must be a string")

        return property_name in obj
    

    @config(inp_type=Any, out_type=bool)
    def isObject(self, inp: Any, *args, **kwargs) -> bool:
        """
        Checks if the input value is an object.
        """
        return isinstance(inp, dict)
    


    @config(inp_type=int, out_type=bool)
    def isEven(self, inp: int, conf: Any, *args, **kwargs) -> bool:
        """
        Checks if a value is even.
        """
        return inp % 2 == 0

    @config(inp_type=int, out_type=bool)
    def isOdd(self, inp: int, conf: Any, *args, **kwargs) -> bool:
        """
        Checks if a value is odd.
        """
        return inp % 2 != 0
    
    
    def parse_date(self, date_str):
        try:
            # Handle 'YYYY-MM-DD' and 'YYYY-MM-DDTHH:MM:SS' formats
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except ValueError:
            raise ValueError(f"Invalid date string: {date_str}")

    @config(inp_type=datetime, out_type=bool)
    def IsPast(self, inp, conf, *args, **kwargs):
        """
        Checks if the given date or datetime is in the past.
        """
        if isinstance(inp, str):
            inp = self.parse_date(inp)
        now = datetime.now()
        return inp < now
    
    @config(inp_type=datetime, out_type=bool)
    def IsFuture(self, inp, conf, *args, **kwargs):
        """
        Checks if the given date or datetime is in the future.
        """
        if isinstance(inp, str):
            inp = self.parse_date(inp)
        now = datetime.now()
        return inp > now

    




logical = Logical()