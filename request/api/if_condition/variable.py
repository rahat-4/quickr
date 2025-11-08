
from automation.datatool.calculation import Calculation

def get_all_calculations():
    return [method for method in dir(Calculation) if callable(getattr(Calculation, method)) and not method.startswith("__")]

def use_calculation(calculation_name, inp, conf=None):
    calculation_obj = Calculation()
    all_calculations = get_all_calculations()
    
    if calculation_name in all_calculations:
        calculation_method = getattr(calculation_obj, calculation_name)
        return calculation_method(inp, conf)
    else:
        raise ValueError(f"Calculation '{calculation_name}' is not available.")
