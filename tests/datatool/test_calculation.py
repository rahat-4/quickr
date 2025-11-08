import pytest
from automation.datatool.calculation import Calculation  

calculation = Calculation()

# Sum Tests
def test_sum_valid_input():
    result = calculation.Sum([1, 2, 3, 4])
    assert result == 10, "Sum of [1, 2, 3, 4] should be 10"

# Subtract Test
def test_subtract_valid_input():
    result = calculation.Subtract([10, 4])
    assert result == 6, "Subtraction of [10, 4] should be 6"

# Average Test
def test_average_valid_input():
    result = calculation.Average([1, 2, 3, 4])
    assert result == 2.5, "Average of [1, 2, 3, 4] should be 2.5"



from automation.datatool.manager import manager

# Sum Test
def test_sum_valid_input():
    result = manager.execute('Calculation.Sum', [1, 2, 3, 4])
    assert result == 10, "Sum of [1, 2, 3, 4] should be 10"

# Subtract Test
def test_subtract_valid_input():
    result = manager.execute('Calculation.Subtract', [10, 4])
    assert result == 6, "Subtraction of [10, 4] should be 6"

# Average Test
def test_average_valid_input():
    result = manager.execute('Calculation.Average', [1, 2, 3, 4])
    assert result == 2.5, "Average of [1, 2, 3, 4] should be 2.5"

# Multiply Test
def test_multiply_valid_input():
    result = manager.execute('Calculation.Multiply', [1, 2, 3, 4])
    assert result == 24, "Multiplication of [1, 2, 3, 4] should be 24"

# Division Test
def test_division_valid_input():
    result = manager.execute('Calculation.Division', [10, 2])
    assert result == 5, "Division of [10, 2] should be 5"

# Minimum Test
def test_minimum_valid_input():
    result = manager.execute('Calculation.Minimum', [1, 2, 3, 4])
    assert result == 1, "Minimum of [1, 2, 3, 4] should be 1"

# Maximum Test
def test_maximum_valid_input():
    result = manager.execute('Calculation.Maximum', [1, 2, 3, 4])
    assert result == 4, "Maximum of [1, 2, 3, 4] should be 4"

# Median Test
def test_median_valid_input():
    result = manager.execute('Calculation.Median', [1, 2, 3, 4])
    assert result == 2.5, "Median of [1, 2, 3, 4] should be 2.5"

# Absolute Test
def test_absolute_valid_input():
    result = manager.execute('Calculation.Absolute', -10)
    assert result == 10, "Absolute value of -10 should be 10"

# Round Test
def test_round_valid_input():
    result = manager.execute('Calculation.Round', 10.7)
    assert result == 11, "Round of 10.7 should be 11"

# RoundUp Test
def test_round_up_valid_input():
    result = manager.execute('Calculation.RoundUp', 10.1)
    assert result == 11, "Round up of 10.1 should be 11"

# RoundDown Test
def test_round_down_valid_input():
    result = manager.execute('Calculation.RoundDown', 10.9)
    assert result == 10, "Round down of 10.9 should be 10"

# Modulus Test
def test_modulus_valid_input():
    result = manager.execute('Calculation.Modulus', [10, 3])
    assert result == 1, "Modulus of [10, 3] should be 1"

# Remainder Test
def test_remainder_valid_input():
    result = manager.execute('Calculation.Remainder', [10, 4])
    assert result == 2, "Remainder of [10, 4] should be 2"

# Random Test
def test_random_valid_input():
    result = manager.execute('Calculation.Random', [1, 10])
    assert 1 <= result < 10, "Random value should be between 1 and 10"

# ToFloat Test
def test_to_float_valid_input():
    result = manager.execute('Calculation.ToFloat', 10)
    assert result == 10.0, "Float conversion of 10 should be 10.0"

# ToInt Test
def test_to_int_valid_input():
    result = manager.execute('Calculation.ToInt', 10.9)
    assert result == 10, "Integer conversion of 10.9 should be 10"
