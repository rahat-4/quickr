'''
from . import config
from functools import reduce
from typing import List, Union, Optional


class Advance:
    @config(inp_type=str, out_type=str)
    def hash_password(self, inp, conf, **kwargs):
        """
        Sum of all numbers in the list
        """
        validate_list_of_numbers(inp)
        return sum(inp)


advance = Advance()


'''