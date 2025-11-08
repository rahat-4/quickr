from aiohttp import web
from sqlalchemy import event
from sqlalchemy.engine import Engine
import time
import contextvars

# Context variables for query count and total query time
current_query_count = contextvars.ContextVar("current_query_count", default=0)
current_query_time = contextvars.ContextVar("current_query_time", default=0.0)
total_query_time = contextvars.ContextVar("total_query_time", default=0.0)


def request_log_middleware():
    @event.listens_for(Engine, "before_cursor_execute")
    def before_cursor_execute(
        conn, cursor, statement, parameters, context, executemany
    ):
        # Increment query count
        current_count = current_query_count.get()
        current_query_count.set(current_count + 1)

        # Store the start time for query execution
        start_time = time.time()
        current_query_time.set(start_time)

    @event.listens_for(Engine, "after_cursor_execute")
    def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        start_time = current_query_time.get()
        if start_time is not None:
            query_execution_time = time.time() - start_time
        else:
            query_execution_time = 0.0

        # Update total query time
        current_total_time = total_query_time.get()
        total_query_time.set(current_total_time + query_execution_time)

    @web.middleware
    async def middleware(request, handler):
        start_time = time.time()

        # Reset query count and total query time for each request
        current_query_count.set(0)
        total_query_time.set(0.0)
        current_query_time.set(0.0)

        try:
            # Handle the request
            response = await handler(request)
        except Exception as e:
            print(f"Error handling request: {e}")
            raise  # Re-raise the exception after logging

        # Calculate total time taken for the request
        total_time = time.time() - start_time

        # Add execution time and query count to response headers
        response.headers["execution-time"] = str(total_time)
        response.headers["query-count"] = str(current_query_count.get())
        response.headers["total-query-time"] = str(total_query_time.get())

        print("Execution time ------------------- ", response.headers["execution-time"])
        print("Query Count ---------------------- ", response.headers["query-count"])
        print(
            "Total Query Time ---------------- ", response.headers["total-query-time"]
        )

        return response

    return middleware
