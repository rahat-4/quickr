from . import config
from collections import defaultdict
import json
from copy import deepcopy
from typing import List, Dict, Any, Union
from functools import reduce

'''
Title: 
Author: Shabrina Shara
Datetime: 07-10-2024 1:33 PM
dependencies: 
'''
class DataOperator:
    @config(inp_type=list[Any], out_type=list[Any])
    def filter_elements(self, inp: List[Any], conf, *args, **kwargs) -> List[Any]:
        """
        Filters elements in the input list based on a condition(Positive,Negative,Non_zero,Zero,Even,Odd) function identifier.
        """
        if not inp:
            raise ValueError("Input list cannot be empty")
        
        condition_identifier = inp[-1]
        elements = inp[:-1]
        
        condition_functions = {
            "positive": lambda x: x > 0,
            "negative": lambda x: x < 0,
            "non_zero": lambda x: x != 0,
            "zero": lambda x: x == 0,
            "even": lambda x: isinstance(x, int) and x % 2 == 0,
            "odd": lambda x: isinstance(x, int) and x % 2 != 0,
        }

        condition = condition_functions.get(condition_identifier)
        if not callable(condition):
            raise ValueError("Invalid condition identifier provided")

        return [item for item in elements if condition(item)]
    

    @config(inp_type=list[Union[Dict[str, Any], str]], out_type=list[Any])
    def pluck(self, inp: List[Union[Dict[str, Any], str]], conf, *args, **kwargs) -> List[Any]:
        """
        Extracts a specific property from each dictionary in the input list.
        """
        if isinstance(inp[-1], str):
            property_name = inp.pop()  
        else:
            property_name = kwargs.get('property_name')
            if not isinstance(property_name, str):
                raise ValueError("The 'property_name' must be a string")

        if not all(isinstance(item, dict) for item in inp):
            raise ValueError("All items in the input list must be dictionaries")

        return [item.get(property_name) for item in inp]
    


    @config(inp_type=list[Dict[str, Any] | str], out_type=Dict[Any, List[Dict[str, Any]]])
    def withGroup(self, inp: List[Union[Dict[str, Any], str]], conf, *args, **kwargs) -> Dict[Any, List[Dict[str, Any]]]:
        """
        Groups elements in the input list based on a property or function.
        """
        if not inp:
            raise ValueError("Input list cannot be empty")
        
        last_item = inp[-1]
        group_by = None
        group_function = None

        if isinstance(last_item, str):
            group_by = last_item
            inp = inp[:-1] 
        elif callable(last_item):
            group_function = last_item
            inp = inp[:-1]  
        else:
            raise ValueError("The last item in the list must be either a string (property name) or a callable function")

        grouped = defaultdict(list)

        if group_by:
            if not isinstance(group_by, str):
                raise ValueError("'group_by' must be a string representing the property name")
            
            for item in inp:
                if not isinstance(item, dict):
                    raise ValueError("All items in the input list must be dictionaries")
                
                key = item.get(group_by)
                grouped[key].append(item)

        elif group_function:
            if not callable(group_function):
                raise ValueError("'group_function' must be a callable")
            
            for item in inp:
                if not isinstance(item, dict):
                    raise ValueError("All items in the input list must be dictionaries")

                key = group_function(item)
                grouped[key].append(item)

        return dict(grouped)
    

    @config(inp_type=list[Dict[str, Any]], out_type=Dict[str, Any])
    def merge(self, inp: List[Dict[str, Any]], conf, *args, **kwargs) -> Dict[str, Any]:
        """
        Merges a list of dictionaries into a single dictionary.
        """
        if not inp:
            raise ValueError("Input list cannot be empty")

        if not all(isinstance(item, dict) for item in inp):
            raise ValueError("All items in the input list must be dictionaries")

        merged = reduce(lambda d1, d2: {**d1, **d2}, inp)

        return merged
    

    @config(inp_type=list[Dict[str, Any]] | List[str], out_type=list[Dict[str, Any]])
    def pick(self, inp: List[Any], conf, *args, **kwargs) -> List[Dict[str, Any]]:
        """
        Picks specified properties from each dictionary in the input list.
        """
        if not inp:
            raise ValueError("Input list cannot be empty")

        properties = inp[-1]
        if not isinstance(properties, list) or not all(isinstance(prop, str) for prop in properties):
            raise ValueError("The last item in the list must be a list of strings representing properties to pick")

        data = inp[:-1]
        if not all(isinstance(item, dict) for item in data):
            raise ValueError("All items in the input list except the last one must be dictionaries")

        result = [{key: item.get(key) for key in properties} for item in data]

        return result
    

    @config(inp_type=list[Union[Dict[str, Any], List[Any]]], out_type=Union[Dict[str, Any], List[Any]])
    def extend(self, inp: List[Any], conf, *args, **kwargs) -> Union[Dict[str, Any], List[Any]]:
        """
        Extends an object or array with additional items.
        """
        if not inp:
            raise ValueError("Input list cannot be empty")

        extension = inp[-1]
        if not isinstance(extension, (dict, list)):
            raise ValueError("The last item in the list must be an object (dictionary) or array (list) to extend")

        base = inp[:-1]
        if not base:
            raise ValueError("Input list must contain at least one object or array to extend")

        if isinstance(base[0], dict):
            if not all(isinstance(item, dict) for item in base):
                raise ValueError("All items except the last one must be dictionaries if extending an object")
            
            result = {**{k: v for d in base for k, v in d.items()}, **extension}

        elif isinstance(base[0], list):
            if not all(isinstance(item, list) for item in base):
                raise ValueError("All items except the last one must be lists if extending an array")
            
            result = [item for sublist in base for item in sublist] + extension

        else:
            raise ValueError("The base items must be either all dictionaries or all lists")

        return result
    


    @config(inp_type=dict[str, Any], out_type=Any)
    def get(self, inp: List[Union[Dict[str, Any], List[Union[str, int]]]], *args, **kwargs) -> Any:
        """
        Retrieves the value at a specified path within a nested object.
        """
        '''
        Example:
            Input:
            {
                "name": "DataOperator.get",
                "inp": [{"a": {"b": {"c": 1}}}, ["a", "b", "c"]]
            }
            
            Output:
            1'''
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items: the object and the path")

        obj = inp[0]
        path = inp[1]

        if not isinstance(obj, dict):
            raise ValueError("The first item in the list must be a dictionary")
        
        if not isinstance(path, list):
            raise ValueError("The second item in the list must be a list of keys/indices")

        def get_value(obj: Union[Dict[str, Any], List[Any]], path: List[Union[str, int]]) -> Any:
            for key in path:
                if isinstance(obj, dict):
                    obj = obj.get(key, None)
                elif isinstance(obj, list):
                    if isinstance(key, int) and 0 <= key < len(obj):
                        obj = obj[key]
                    else:
                        return None
                else:
                    return None
            return obj

        return get_value(obj, path)
    


    @config(inp_type=dict[str, Any], out_type=Any)
    def getObject(self, inp: List[Union[Dict[str, Any], List[Union[str, int]]]], *args, **kwargs) -> Any:
        """
        Retrieves the object at a specified path within a nested object.
        """
        '''Example:
            Input:
            {
                "name": "DataOperator.getObject",
                "inp": [{"a": {"b": {"c": {"d": 2}}}}, ["a", "b", "c"]]
            }
            
            Output:
            {"d": 2}'''
        
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items: the object and the path")

        obj = inp[0]
        path = inp[1]

        if not isinstance(obj, dict):
            raise ValueError("The first item in the list must be a dictionary")
        
        if not isinstance(path, list):
            raise ValueError("The second item in the list must be a list of keys/indices")

        def get_object(obj: Union[Dict[str, Any], List[Any]], path: List[Union[str, int]]) -> Any:
            for key in path:
                if isinstance(obj, dict):
                    obj = obj.get(key, None)
                elif isinstance(obj, list):
                    if isinstance(key, int) and 0 <= key < len(obj):
                        obj = obj[key]
                    else:
                        return None
                else:
                    return None
            return obj

        return get_object(obj, path)


    
    @config(inp_type=str, out_type=dict)
    def JSONparse(self, inp, conf, *args, **kwargs):
        """
        Parses JSON data.
        """
        return json.loads(inp)

    @config(inp_type=dict, out_type=str)
    def JSONstringify(self, inp, conf, *args, **kwargs):
        """
        Converts an object to a JSON string.
        """
        return json.dumps(inp)

   
    @config(inp_type=str, out_type=list)
    def toPath(self, inp, conf, *args, **kwargs):
        """
        Converts a string to a path (list of keys).
        """
        return inp.split('.')



json_operator = DataOperator()