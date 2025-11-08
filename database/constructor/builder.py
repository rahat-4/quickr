import asyncio
from sqlalchemy.future import select
from .models import QueryStep, QueryBuilder
from .choices import StepStatus
from database.appdb.manager.model_manager import ModelManager
from .handler import group_handler
from .formater import filter_formater, normalize, DataReplacer


class QueryBuilderManager:
    def __init__(self, query_builder):
        """
        Initialize the QueryBuilderManager with a QueryBuilder instance.
        """
        self.query_builder = query_builder
        self.steps = sorted(query_builder.steps, key=lambda step: step.step_order)

    async def __call__(self):
        """
        Magic method to allow direct calling of QueryBuilderManager instance for execution.
        This will execute the query builder asynchronously step by step.
        """
        return await self.execute_all_steps()

    def __iter__(self):
        """
        This method to iterate over the steps of the query builder.
        """
        return iter(self.steps)

    def __getitem__(self, index):
        """
        This method to retrieve a specific step by index.
        """
        return self.steps[index]

    async def execute_all_steps(self):
        """
        Execute all steps in order, passing the results of the previous step to the next step.
        """

        step_results = {}
        store_normalize = []
        for step in self.steps:
            step_results[f"step_{step.step_order}"] = await self.execute_step(
                step, previous_result=step_results, store_normalize=store_normalize
            )
        return step_results

    async def filterChack(self):
        pass

    def typeWrapper(self, type):
        RESPONSE_TYPES = {
            "all": lambda query_set: query_set.find(),
            "first": lambda query_set: query_set.first(),
            "last": lambda query_set: query_set.last(),
            "count": lambda query_set: query_set.count(),
            "exists": lambda query_set: query_set.exists(),
            "value_list": lambda query_set: query_set.values_list(),
            "values": lambda query_set: query_set.values(),
            "avg": lambda query_set: query_set.average(),
            "sum": lambda query_set: query_set.sum(),
            "min": lambda query_set: query_set.min(),
            "max": lambda query_set: query_set.max(),
            "distinct": lambda query_set: query_set.distinct(),
        }

        if type in RESPONSE_TYPES:
            return RESPONSE_TYPES[type]
        else:
            raise ValueError(f"Invalid response type: {type}")

    async def execute_step(self, step, previous_result=None, store_normalize=None):
        """
        Execute a single step asynchronously, using the result of the previous step if applicable.
        """

        model_manager = ModelManager()

        await model_manager._get_connector(step.model.database_id)
        model = await model_manager.get_model(step.model.name)
        update_normalize = await normalize.normalize(previous_result)

        if update_normalize:
            store_normalize.append(update_normalize)

        # replace macros with normalizer data. macros {{"step_1.name"}}

        print("store_normalize: ", store_normalize)
        # If there's a filtering group, apply it to the query
        if step.filtering:
            data = await group_handler.get_group(step.filtering_id)
            print("data: ", data)
            formatted_data = await filter_formater.process_group(data)
            print("formatted_data: ", formatted_data)

            if store_normalize:
                # replace macros with formatter data. macros {{"step_1.name"}}
                replacer = DataReplacer(store_normalize, formatted_data)

                replace_data = await replacer.format_data()
                formatted_data = replace_data
                print("Final formatted_data: ", formatted_data)

            query_set = model.objects.find(formatted_data)
        else:
            query_set = model.objects.find()

        if step.sortColumn:
            query_set = query_set.order_by(*step.sortColumn)

        # Apply limit if specified
        if step.limit:
            query_set = query_set.limit(step.limit)

        if step.selectColumn:
            query_set = query_set.only(*step.selectColumn)

        if step.sortOrder:
            query_set = query_set.sort_order(step.sortOrder.value)

        if step.excludeColumn:
            query_set = query_set.ignore(*step.excludeColumn)

        if step.responseType:
            query_set = self.typeWrapper(step.responseType.value)(query_set)

        if step.excludeRows:
            query_set = query_set.exclude(step.excludeRows)

        # if step.select_related:
        #     query_set = query_set.select_related(*step.select_related)

        result = await query_set

        # return await Data.__json__
        step_model_data = (
            await result.__json__ if not isinstance(result, int) else result
        )

        step.responseData = step_model_data
        step.status = StepStatus.COMPLETED

        # # Simulate some async operation or database query
        # await asyncio.sleep(1)  # Simulating async processing

        responseData = step.responseData
        # update = await QueryStep.objects.update(
        #     id=step.id,
        #     status=step.status,
        #     responseData=responseData,
        # )

        return responseData

        # except Exception as e:
        #     step.status = StepStatus.FAILED
        #     update = await QueryStep.objects.update(id=step.id, status=step.status)
        #     # await self.session.commit()
        #     print(f"Step {step.step_order} failed: {str(e)}")
        #     raise

    async def reset(self):
        """
        Reset all steps to their initial status.
        """
        for step in self.steps:
            step.status = StepStatus.PENDING
            step.responseData = None

            update = await QueryStep.objects.update(
                id=step.id, status=step.status, responseData=step.responseData
            )

        if update:
            return True

        return False

        # await self.session.commit()


# if query_builder:
#     # Initialize the manager and execute the steps
#     manager = QueryBuilderManager(query_builder, session)

#     # Option 1: Directly call the manager to execute all steps
#     results = await manager()

#     # Option 2: Execute all steps explicitly
#     # results = await manager.execute_all_steps()

#     print("Execution completed:", results)
