from automation.datatool.manager import manager
from datetime import datetime, date


# Age Test
def test_age_valid_input():
    result = manager.execute('Datetime.Age', '2000-01-01')  
    assert result == 24, "Age of a person born on 2000-01-01 should be 24"


def test_age_in_months_valid_input():
    birth_date = datetime(2000, 1, 1)
    current_date = datetime.now()
    age_in_months = (current_date.year - birth_date.year) * 12 + (current_date.month - birth_date.month)
    result = manager.execute('Datetime.AgeInMonths', '2000-01-01')
    assert result == age_in_months, f"Age in months should be {age_in_months}"


# AgeInDays Test
def test_age_in_days_valid_input():
    result = manager.execute('Datetime.AgeInDays', '2000-01-01')  
    assert result > 8775, "Age in days for a person born on 2000-01-01 should be over 8775"

# FullAge Test
def test_full_age_valid_input():
    result = manager.execute('Datetime.FullAge', '2000-01-01')  
    print(result)
    assert result.startswith('24 years, 9 months'), "Full age description should match"

# CurrentYear Test
def test_current_year():
    result = manager.execute('Datetime.CurrentYear', [])
    assert result == datetime.now().year, "The current year should match system year"

# CurrentMonth Test
def test_current_month():
    result = manager.execute('Datetime.CurrentMonth', [])
    assert result == datetime.now().month, "The current month should match system month"

# CurrentDay Test
def test_current_day():
    result = manager.execute('Datetime.CurrentDay', [])
    assert result == datetime.now().day, "The current day should match system day"

# CurrentMonthName Test
def test_current_month_name():
    result = manager.execute('Datetime.CurrentMonthName', [])
    assert result == datetime.now().strftime("%B"), "The current month name should match system month name"

# Today Test
def test_today():
    result = manager.execute('Datetime.Today', [])
    assert result == date.today().strftime("%Y-%m-%d"), "Today's date should match system date"

# CurrentDateTime Test
def test_current_datetime():
    result = manager.execute('Datetime.CurrentDateTime', [])
    assert result.startswith(datetime.now().strftime("%Y-%m-%d")), "Current date-time should match"

# GetYear Test
def test_get_year_valid_input():
    result = manager.execute('Datetime.GetYear', '2023-05-15')  
    assert result == 2023, "The year extracted should be 2023"

# GetMonth Test
def test_get_month_valid_input():
    result = manager.execute('Datetime.GetMonth', '2023-05-15') 
    assert result == 5, "The month extracted should be May (5)"

# GetDay Test
def test_get_day_valid_input():
    result = manager.execute('Datetime.GetDay', '2023-05-15') 
    assert result == 15, "The day extracted should be 15"

# GetHour Test
def test_get_hour_valid_input():
    result = manager.execute('Datetime.GetHour', '2023-05-15T14:45:30')  
    assert result == 14, "The hour extracted should be 14"

# GetMinute Test
def test_get_minute_valid_input():
    result = manager.execute('Datetime.GetMinute', '2023-05-15T14:45:30')  
    assert result == 45, "The minute extracted should be 45"

# GetSecond Test
def test_get_second_valid_input():
    result = manager.execute('Datetime.GetSecond', '2023-05-15T14:45:30')  
    assert result == 30, "The second extracted should be 30"
