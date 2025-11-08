from request.api.views import ApiView
from request.api.if_condition.handler import *
from aiohttp import web
import json


class IfConditionView(ApiView):
    async def post(self):
        data = await self.request.json()
        conditions = data.get('conditions', [])
        main_operator = data.get('group_operator', 'and')
        self.results = self.initialize_results()

        # Parse conditions
        parsed_conditions, all_results = self.evaluate_conditions(data, conditions)

        final_result = self.evaluate_group_conditions(all_results, main_operator)

        if_action = IfAction(parsed_conditions, true_action, false_action)
        action_result = if_action.execute(data)

        self.results["final_result"] = final_result
        self.results["if_condition_result"] = action_result

        return web.json_response(self.results)


    def initialize_results(self):
        return {
            "individual_conditions": [],
            "group_conditions": []
        }

    def evaluate_conditions(self, data, conditions):
        parsed_conditions = parse_conditions(data)
        all_results = []

        for cond in conditions:
            if 'operator' in cond:
                result = self.evaluate_individual_condition(cond, data)
                all_results.append(result)
            elif 'group' in cond:
                result = self.evaluate_group_condition(cond, data)
                all_results.append(result)

        return parsed_conditions, all_results

    def evaluate_individual_condition(self, cond, data):
        condition = Condition(cond['variable'], cond['operator'], cond['value'])
        var_value = data.get(cond['variable'], None)  
        result = condition.evaluate(var_value)
        self.results["individual_conditions"].append({
            "condition": cond,
            "result": result
        })
        return result

    def evaluate_group_condition(self, cond, data):
        group_conditions = [Condition(c['variable'], c['operator'], c['value']) for c in cond['group']]
        group_operator = cond.get('group_operator', 'and')
        group_condition = GroupCondition(group_conditions, group_operator)
        result = group_condition.evaluate(data)
        self.results["group_conditions"].append({
            "conditions": cond['group'],
            "operator": group_operator,
            "result": result
        })
        return result

    def evaluate_group_conditions(self, all_results, main_operator):
        if main_operator == 'and':
            return all(all_results)
        elif main_operator == 'or':
            return any(all_results)
        else:
            raise ValueError("Invalid operator for main condition evaluation")
