
import re
class Condition:
    def __init__(self, variable, operator, value):
        self.variable = variable
        self.operator = operator
        self.value = value

    '''def _get_var_value(self, context):
        # Handle if the variable is already a direct value
        if isinstance(self.variable, (int, float, str, list, dict)):
            return self.variable
        
        # Handle variable lookup in context dictionary
        if isinstance(context, dict):
            var_value = context.get(self.variable)
            if var_value is None:
                raise ValueError(f"Variable {self.variable} not found in context")
            return var_value
        return context'''
    
    def _get_var_value(self, context):
        # Handle if the variable is already a direct value
        if isinstance(self.variable, (int, float, str, list, dict)):
            return self.variable
        
        # Handle variable lookup in context dictionary
        if isinstance(context, dict):
            var_value = context.get(self.variable)
            if var_value is None:
                raise ValueError(f"Variable {self.variable} not found in context")
            try:
                # Convert var_value to the appropriate type (if needed)
                return float(var_value) if isinstance(self.value, float) else int(var_value)
            except ValueError:
                raise TypeError(f"Cannot convert variable {self.variable} to type of value {self.value}")
        return context

    def _evaluate_operator(self, var_value):
        # Operator logic
        if self.operator == "equals":
            return var_value == self.value
        elif self.operator == "not_equals":
            return var_value != self.value
        elif self.operator == "greater_than":
            return var_value > self.value
        elif self.operator == "greater_than_or_equal":
            return var_value >= self.value
        elif self.operator == "less_than":
            return var_value < self.value
        elif self.operator == "less_than_or_equal":
            return var_value <= self.value
        elif self.operator == "contains":
            return self.value in var_value
        elif self.operator == "does_not_contain":
            return self.value not in var_value
        elif self.operator == "starts_with":
            return str(var_value).startswith(str(self.value))
        elif self.operator == "does_not_start_with":
            return not str(var_value).startswith(str(self.value))
        elif self.operator == "ends_with":
            return str(var_value).endswith(str(self.value))
        elif self.operator == "does_not_end_with":
            return not str(var_value).endswith(str(self.value))
        elif self.operator == "is_of_type":
            return isinstance(var_value, self.value)
        elif self.operator == "matches_regex":
            return re.match(self.value, str(var_value)) is not None
        elif self.operator == "does_not_match_regex":
            return re.match(self.value, str(var_value)) is None
        elif self.operator == "length_equals":
            return len(str(var_value)) == self.value
        return False
    
    def evaluate(self, context):
        var_value = self._get_var_value(context)
        return self._evaluate_operator(var_value)

class GroupCondition:
    def __init__(self, conditions, operator):
        self.conditions = conditions
        self.operator = operator  # "and" or "or"

    def evaluate(self, context):
        results = [condition.evaluate(context) for condition in self.conditions]
        return all(results) if self.operator == "and" else any(results)

class IfAction:
    def __init__(self, conditions, true_action, false_action=None):
        self.conditions = conditions  # Can be a single condition or a list of conditions
        self.true_action = true_action
        self.false_action = false_action

    def evaluate_conditions(self, context):
        if isinstance(self.conditions, list):
            return all(self._evaluate_single_condition(condition, context) for condition in self.conditions)
        else:
            return self._evaluate_single_condition(self.conditions, context)

    def _evaluate_single_condition(self, condition, context):
        if isinstance(condition, Condition):
            return condition.evaluate(context)
        elif isinstance(condition, GroupCondition):
            return condition.evaluate(context)
        return False

    def execute(self, context):
        if self.evaluate_conditions(context):
            return self.true_action()
        elif self.false_action:
            return self.false_action()

def parse_conditions(data):
    conditions = []
    
    for item in data['conditions']:
        if 'group' in item:
            group_conditions = [Condition(cond['variable'], cond['operator'], cond['value']) for cond in item['group']]
            group_operator = item.get('group_operator', 'and')
            conditions.append(GroupCondition(group_conditions, group_operator))
        else:
            conditions.append(Condition(item['variable'], item['operator'], item['value']))
    
    group_operator = data.get('group_operator', 'and')
    return GroupCondition(conditions, group_operator)

def true_action():
    return True

def false_action():
    return False
