from . import config
from datetime import datetime, date
from datetime import datetime as dt
from dateutil.parser import parse
from typing import Union

class Datetime:

    @config(inp_type=Union[date, datetime, str], out_type=int)
    def Age(self, inp, conf, **kwargs) -> int:
        """
        Calculate the age based on the given date of birth.
        """
        inp = _parse_date(inp)
        today = date.today()
        age = today.year - inp.year - ((today.month, today.day) < (inp.month, inp.day))
        return age
        

    @config(inp_type=Union[date, datetime, str], out_type=int)
    def AgeInMonths(self, inp, conf, **kwargs) -> int:
        """
        Calculate the age based on the given date of birth.
        """
        inp = _parse_date(inp)
        today = date.today()
        months = (today.year - inp.year) * 12 + today.month - inp.month
        if today.day < inp.day:
            months -= 1
        return months

    @config(inp_type=Union[date, datetime, str], out_type=int)
    def AgeInDays(self, inp, conf, **kwargs) -> int:
        """
        Calculate the age based on the given date of birth.
        """
        inp = _parse_date(inp)
        today = date.today()
        return (today - inp).days

    @config(inp_type=Union[date, datetime, str], out_type=str)
    def FullAge(self, inp, conf, **kwargs) -> int:
        """
        Calculate the age based on the given date of birth.
        """
        inp = _parse_date(inp)
        today = date.today()
        years = today.year - inp.year
        if (today.month, today.day) < (inp.month, inp.day):
            years -= 1

        months = today.month - inp.month
        if months < 0:
            months += 12

        days = today.day - inp.day
        if days < 0:
            prev_month = today.month - 1 if today.month > 1 else 12
            prev_year = today.year - 1 if today.month == 1 else today.year
            days += (
                date(prev_year, prev_month, 1) - date(prev_year, prev_month - 1, 1)
            ).days

        return f"{years} years, {months} months, {days} days"

    @config(out_type=int)
    def CurrentYear(self, inp, conf, **kwargs) -> int:
        """
        Get the current year.
        """
        return dt.now().year

    @config(out_type=int)
    def CurrentMonth(self, inp, conf, **kwargs) -> int:
        """
        Get the current month.
        """
        return dt.now().month

    @config(out_type=int)
    def CurrentDay(self, inp, conf, **kwargs) -> int:
        """
        Get the current day of the month.
        """
        return dt.now().day

    @config(out_type=str)
    def CurrentMonthName(self, inp, conf, *args, **kwargs) -> str:
        """
        Get the current month in full text format (e.g., 'September').
        """
        return dt.now().strftime("%B")

    @config(out_type=str)
    def Today(self, inp, conf, *args, **kwargs) -> str:
        """
        Get the current date in 'YYYY-MM-DD' format.
        """
        return date.today().strftime("%Y-%m-%d")

    @config(out_type=str)
    def CurrentDateTime(self, inp, conf, *args, **kwargs) -> str:
        """
        Get the current date and time in 'YYYY-MM-DD HH:MM' format.
        """
        return dt.now().strftime("%Y-%m-%d %H:%M:%S")

    
    @config(inp_type=Union[date, datetime, str], out_type=int)
    def GetYear(self, inp, conf, **kwargs) -> int:
        """
        Get the year from a date or datetime object or a string representing a date/datetime.
        """
        if isinstance(inp, (date, dt)):
            return inp.year
        elif isinstance(inp, str):
            inp = _parse_datetime(inp)
            return inp.year
        else:
            raise ValueError(
                "Input must be a date, datetime, or string representing a date/datetime."
            )


    @config(inp_type=Union[date, datetime, str], out_type=int)
    def GetMonth(self, inp, conf, **kwargs) -> int:
        """
        Get the month from a date or datetime object or a string representing a date/datetime.
        """
        if isinstance(inp, (date, dt)):
            return inp.month
        elif isinstance(inp, str):
            inp = _parse_datetime(inp)
            return inp.month
        else:
            raise ValueError(
                "Input must be a date, datetime, or string representing a date/datetime."
            )

    @config(inp_type=Union[date, datetime, str], out_type=int)
    def GetDay(self, inp, conf, **kwargs) -> int:
        """
        Get the day of the month from a date or datetime object or a string representing a date/datetime.
        """
        if isinstance(inp, (date, dt)):
            return inp.day
        elif isinstance(inp, str):
            inp = _parse_datetime(inp)
            return inp.day
        else:
            raise ValueError(
                "Input must be a date, datetime, or string representing a date/datetime."
            )

    @config(inp_type=Union[datetime, str], out_type=int)
    def GetHour(self, inp, conf, **kwargs) -> int:
        """
        Get the hour from a datetime object or a string representing a datetime.
        """
        if isinstance(inp, dt):
            return inp.hour
        elif isinstance(inp, str):
            inp = _parse_datetime(inp)
            return inp.hour
        else:
            raise ValueError(
                "Input must be a datetime object or a string representing a datetime."
            )

    @config(inp_type=Union[datetime, str], out_type=int)
    def GetMinute(self, inp, conf, **kwargs) -> int:
        """
        Get the minute from a datetime object or a string representing a datetime.
        """
        print(f"Received input: {inp}")  # Debugging line
        if isinstance(inp, dt):
            return inp.minute
        elif isinstance(inp, str):
            try:
                inp = _parse_datetime(inp)
                print(f"Parsed datetime: {inp}")  # Debugging line
                return inp.minute
            except ValueError as e:
                print(f"Parsing error: {e}")  # Debugging line
                raise
        else:
            raise ValueError(
                "Input must be a datetime object or a string representing a datetime."
            )

    @config(inp_type=Union[datetime, str], out_type=int)
    def GetSecond(self, inp, conf, **kwargs) -> int:
        """
        Get the second from a datetime object or a string representing a datetime.
        """
        if isinstance(inp, dt):
            return inp.second
        elif isinstance(inp, str):
            inp = _parse_datetime(inp)
            return inp.second
        else:
            raise ValueError(
                "Input must be a datetime object or a string representing a datetime."
            )


def _parse_datetime(inp: str):
    """
    Parse a datetime string using various formats.

    :param inp: String representation of a datetime.
    :return: Corresponding datetime object.
    :raises ValueError: If the string cannot be parsed.
    """
    try:
        return parse(inp)
    except ValueError:
        raise ValueError("String must be in a recognizable datetime format.")


#def _parse_date(inp: str | date | dt) -> date:
def _parse_date(inp: Union[str, date, dt]) -> date:

    """
    Parse input into a date object.
    """
    if isinstance(inp, str):
        return _parse_datetime(inp).date()
    elif isinstance(inp, datetime):
        return inp.date()
    elif isinstance(inp, date):
        return inp
    else:
        raise ValueError(
            "Input must be a date object, datetime object, or a string representing a date."
        )


datetime = Datetime()

