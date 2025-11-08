from . import config
from functools import reduce
from typing import List, Union, Optional


def validate_list_of_numbers(
    inp: Optional[List[Union[int, float]]],
    min_length: int = 0,
    max_length: int = None,
    exact_length: int = None,
) -> None:
    if inp is None:
        raise ValueError("Input cannot be None")
    if not isinstance(inp, list):
        raise ValueError("Input must be a list")
    if not all(isinstance(x, (int, float)) for x in inp):
        raise ValueError("All elements in the list must be numbers")
    if len(inp) < min_length:
        raise ValueError("The list does not meet the minimum length requirement")
    if max_length is not None and len(inp) > max_length:
        raise ValueError("The list exceeds the maximum length requirement")
    if exact_length is not None and len(inp) != exact_length:
        raise ValueError(f"Exactly {exact_length} numbers are required")


def validate_number(inp: Optional[Union[int, float]]) -> None:
    if inp is None:
        raise ValueError("Input cannot be None")
    if not isinstance(inp, (int, float)):
        raise ValueError("Input must be an integer or float")


class Calculation:
    @config(inp_type=list[int | float], out_type=int | float)
    def Sum(self, inp, conf, **kwargs):
        """
        Sum of all numbers in the list
        """
        validate_list_of_numbers(inp)
        return sum(inp)

    @config(inp_type=list[int | float], out_type=int | float)
    def Subtract(self, inp, conf, **kwargs):
        """
        Subtraction of the two value
        """
        validate_list_of_numbers(inp, exact_length=2)
        return inp[0] - inp[1]

    @config(inp_type=list[int | float], out_type=int | float)
    def Average(self, inp, conf, *args, **kwargs):
        """
        Average of all numbers in the list
        """
        validate_list_of_numbers(inp, min_length=1)
        return sum(inp) / len(inp)

    @config(inp_type=list[int | float], out_type=int | float)
    def Multiply(self, inp, conf, *args, **kwargs):
        """
        Multiply all numbers in the list
        """
        validate_list_of_numbers(inp, min_length=1)
        return reduce(lambda x, y: x * y, inp)

    @config(inp_type=list[int | float], out_type=int | float)
    def Division(self, inp, conf, **kwargs):
        """
        Division of two numbers on the list
        """
        validate_list_of_numbers(inp, exact_length=2)
        return inp[0] / inp[1]

    @config(inp_type=list[int | float], out_type=int | float)
    def Minimum(self, inp, conf, *args, **kwargs):
        """
        Minimum value in the list
        """
        validate_list_of_numbers(inp, min_length=1)
        return min(inp)

    @config(inp_type=list[int | float], out_type=int | float)
    def Maximum(self, inp, conf, *args, **kwargs):
        """
        Maximum value in the list
        """
        validate_list_of_numbers(inp, min_length=1)
        return max(inp)

    @config(inp_type=list[int | float], out_type=int | float)
    def Median(self, inp, conf, *args, **kwargs):
        """
        Median value in the list
        """
        from statistics import median

        validate_list_of_numbers(inp, min_length=1)
        return median(inp)

    @config(inp_type=int | float, out_type=int | float)
    def Absolute(self, inp, conf, *args, **kwargs):
        """
        Absolute value of the given value
        """
        validate_number(inp)
        return abs(inp)

    @config(inp_type=int | float, out_type=int)
    def Round(self, inp, conf, *args, **kwargs) -> int:
        """
        Round value
        """
        validate_number(inp)
        return round(inp)

    @config(inp_type=int | float, out_type=int)
    def RoundUp(self, inp, conf, *args, **kwargs) -> int:
        """
        Round up to the nearest integer
        """
        from math import ceil

        validate_number(inp)
        return ceil(inp)

    @config(inp_type=int | float, out_type=int)
    def RoundDown(self, inp, conf, *args, **kwargs):
        """
        Round Down to the nearest integer
        """
        from math import floor

        validate_number(inp)
        return floor(inp)

    @config(inp_type=list[int | float], out_type=int | float)
    def Modulus(self, inp, conf, *args, **kwargs):
        """
        Modulus of two numbers in the list
        """
        validate_list_of_numbers(inp, exact_length=2)
        return inp[0] % inp[1]

    @config(inp_type=list[int | float], out_type=int | float)
    def Remainder(self, inp, conf, *args, **kwargs):
        """
        Remainder of the division of the first number by the second in the list
        """
        validate_list_of_numbers(inp, exact_length=2)
        return inp[0] % inp[1]

    @config(inp_type=list[int | float], out_type=int | float)
    def Random(
        self, inp: Optional[List[Union[int, float]]], conf, *args, **kwargs
    ) -> Union[int, float]:
        """
        Random value within a specified range
        If one value is provided, the range is [0, inp[0]).
        If two values are provided, the range is [inp[0], inp[1]).
        """
        from random import randrange

        validate_list_of_numbers(inp, max_length=3)

        if inp is None:
            return randrange(0, 1)

        if len(inp) == 1:
            return randrange(0, int(inp[0]))

        if len(inp) == 2:
            return randrange(int(inp[0]), int(inp[1]))

        if len(inp) == 3:
            return randrange(int(inp[0]), int(inp[1]), int(inp[2]))

        raise ValueError("Input list must contain either one or two numeric values")

    @config(inp_type=int | float, out_type=float)
    def ToFloat(self, inp, conf, *args, **kwargs) -> float:
        """
        Converts to float
        """
        validate_number(inp)
        return float(inp)

    @config(inp_type=int | float, out_type=int)
    def ToInt(self, inp, conf, *args, **kwargs) -> int:
        """
        Converts to integer
        """
        validate_number(inp)
        return int(inp)


calculation = Calculation()