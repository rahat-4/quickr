from . import config
from typing import List, Union

'''
Title: 
Author: Shabrina Shara
Datetime: 07-10-2024 12:46 PM
dependencies: 
'''


class Textify:
    @config(inp_type=str, out_type=str)
    def Capitalize(self, inp, conf, *args, **kwargs):
        """
        Capitalizes the first letter of the input string.
        """
        if not isinstance(inp, str):
            raise ValueError("Input must be a string")

        return inp.capitalize()

    @config(inp_type=str, out_type=str)
    def CapitalizeAll(self, inp, conf, *args, **kwargs):
        """
        Capitalizes the first letter of each word in the input string.
        """
        if not isinstance(inp, str):
            raise ValueError("Input must be a string")

        return inp.title()

    @config(inp_type=str, out_type=str)
    def Uppercase(self, inp, conf, *args, **kwargs):
        """
        Converts the input string to uppercase.
        """
        if not isinstance(inp, str):
            raise ValueError("Input must be a string")

        return inp.upper()

    @config(inp_type=str, out_type=str)
    def Lowercase(self, inp, conf, *args, **kwargs):
        """
        Converts the input string to lowercase.
        """
        if not isinstance(inp, str):
            raise ValueError("Input must be a string")

        return inp.lower()

    @config(inp_type=list[str | int], out_type=str)
    def First(self, inp: List[Union[str, int]], conf, *args, **kwargs) -> str:
        """
        Retrieves the first `length` characters of the input string.
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        if not isinstance(inp[0], str):
            raise ValueError("The first item in the list must be a string")

        if not isinstance(inp[1], int) or inp[1] < 1:
            raise ValueError("The second item in the list must be a positive integer")

        string = inp[0]
        length = inp[1]

        return string[:length]

    @config(inp_type=list[str | int], out_type=str)
    def Last(self, inp: List[Union[str, int]], conf, *args, **kwargs) -> str:
        """
        Retrieves the last `length` characters of the input string.
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        if not isinstance(inp[0], str):
            raise ValueError("The first item in the list must be a string")

        if not isinstance(inp[1], int) or inp[1] < 1:
            raise ValueError("The second item in the list must be a positive integer")

        string = inp[0]
        length = inp[1]

        return string[-length:]

    @config(inp_type=list[str | int], out_type=str)
    def TruncateWords(self, inp: List[Union[str, int]], conf, *args, **kwargs) -> str:
        """
        Truncates the input string to a specified number of words.
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        if not isinstance(inp[0], str):
            raise ValueError("The first item in the list must be a string")

        if not isinstance(inp[1], int) or inp[1] < 0:
            raise ValueError(
                "The second item in the list must be a non-negative integer"
            )

        string = inp[0]
        num_words = inp[1]

        words = string.split()
        truncated_words = words[:num_words]

        return " ".join(truncated_words)

    @config(inp_type=str, out_type=str)
    def Trim(self, inp, conf, *args, **kwargs):
        """
        Removes whitespace from both ends of the input string.
        """
        if not isinstance(inp, str):
            raise ValueError("Input must be a string")

        return inp.strip()

    @config(inp_type=str, out_type=str)
    def TrimLeft(self, inp, conf, *args, **kwargs):
        """
        Removes whitespace from the left end of the input string.
        """
        if not isinstance(inp, str):
            raise ValueError("Input must be a string")

        return inp.lstrip()

    @config(inp_type=str, out_type=str)
    def TrimRight(self, inp, conf, *args, **kwargs):
        """
        Removes whitespace from the right end of the input string.
        """
        if not isinstance(inp, str):
            raise ValueError("Input must be a string")

        return inp.rstrip()

    @config(inp_type=list[str], out_type=str)
    def concat(self, inp: List[str], conf, *args, **kwargs) -> str:
        """
        Concatenates all strings in the input list.
        """
        if not all(isinstance(item, str) for item in inp):
            raise ValueError("All items in the list must be strings")

        return "".join(inp)

    @config(inp_type=str, out_type=str)
    def Chop(self, inp, **kwargs):
        """
        Removes the last character of the input string.
        """
        if not isinstance(inp, str):
            raise ValueError("Input must be a string")

        if len(inp) == 0:
            raise ValueError("Input string cannot be empty")

        return inp[:-1]

    @config(inp_type=list[str | int], out_type=list[str])
    def split(self, inp: List[Union[str, int]], conf, *args, **kwargs) -> List[str]:
        """
        Splits the input string into a list of substrings using the specified delimiter.
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        if not isinstance(inp[0], str):
            raise ValueError("The first item in the list must be a string")

        if not isinstance(inp[1], str):
            raise ValueError(
                "The second item in the list must be a string representing the delimiter"
            )

        string = inp[0]
        delimiter = inp[1]

        return string.split(delimiter)

    @config(inp_type=str, out_type=int)
    def InputLength(self, inp, conf, *args, **kwargs):
        """
        Gets the length of the input text.
        """
        if not isinstance(inp, str):
            raise ValueError("Input must be a string")

        return len(inp)

    @config(inp_type=list[str | int], out_type=int)
    def occurrences(self, inp: List[Union[str, int]], conf, *args, **kwargs) -> int:
        """
        Counts the occurrences of a substring in the input string.
        """
        if len(inp) != 2:
            raise ValueError("Input list must contain exactly two items")

        if not isinstance(inp[0], str):
            raise ValueError("The first item in the list must be a string")

        if not isinstance(inp[1], str):
            raise ValueError(
                "The second item in the list must be a string representing the substring to count"
            )

        string = inp[0]
        substring = inp[1]

        return string.count(substring)

    @config(inp_type=str, out_type=str)
    def Reverse(self, inp, conf, *args, **kwargs):
        """
        Reverses the input string.
        """
        if not isinstance(inp, str):
            raise ValueError("Input must be a string")

        return inp[::-1]


textify = Textify()