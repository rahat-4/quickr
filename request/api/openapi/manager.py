from .parameters import query_params, header_params, path_params
from .validate_fields import generate_schema_from_model
from .responses import success_response_schema, error_response_schema
import inspect
from database.table import Table
from database.appdb.models import Endpoint, Field, ApiParam
from request.api.dynamic.generator import PayloadGenerator

api_spec = {
    "openapi": "3.0.0",
    "info": {
        "title": "Quikcr",
        "version": "1.0.0",
        "description": "Quikcr API descriptions",
    },
    "paths": {},
    "components": {"schemas": {}, "securitySchemes": {}},
    "security": [],
}


def create_security_schemes():
    security_schemes = {}
    security = []

    for header_name, header_param in header_params.items():
        if header_param.get("security"):
            security_schemes[header_name] = {
                "type": "apiKey",
                "in": "header",
                "name": header_name,
            }
            security.append({header_name: []})

    security_schemes["BearerAuth"] = {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }
    security.append({"BearerAuth": []})

    return security_schemes, security


async def add_parameter(method_spec, param_name, param_spec, param_type, http_method):
    required = param_spec.get("required", False)
    if required is None or (isinstance(required, dict) and not required):
        return
    if isinstance(required, dict):
        if http_method in required:
            required = required[http_method]
        else:
            return

    method_spec["parameters"].append(
        {
            "name": param_name,
            "in": param_type,
            "required": required,
            "schema": {"type": param_spec["type"]},
            "description": param_spec.get("description", ""),
        }
    )


async def get_schemas(model):
    schemas = {}
    if model:
        model_name = model._meta.name
        schemas[model_name] = await generate_schema_from_model(model)
    return schemas


async def generate_openapi_spec(app):
    for route in app.router.routes():
        path = ""
        if "StaticResource" in str(type(route.resource)):
            # path = route.resource.get_info()["directory"]
            continue
        elif "DynamicResource" in str(type(route.resource)):
            path = route.resource._formatter
        else:
            path = route.resource._path

        http_method = route.method.lower()

        if http_method not in ["get", "post", "put", "delete", "*"]:
            continue

        handler_class = route.handler
        if not inspect.isclass(handler_class):
            continue
        model = getattr(handler_class, "model", None)

        available_method = ["get", "post", "put", "delete"]

        if handler_class.__name__ == "AppModelView":
            for table_name in Table._get_table():
                table_class = Table._get_table(table_name)
                new_path = "/core/crud/" + table_name

                api_spec["paths"].setdefault(new_path, {})
                for method in available_method:
                    api_spec["paths"][new_path][method] = await create_method_spec(
                        method=method,
                        handler_class=handler_class,
                        model=table_class,
                        model_name=table_name,
                    )

                api_spec["components"]["schemas"].update(
                    {table_name: await generate_schema_from_model(table_class)}
                )

        elif handler_class.__name__ == "IncomingView":
            endpoints = await Endpoint.objects.find()

            async for endpoint in endpoints:
                path = "/" + endpoint.path
                http_method = endpoint.method.value.lower()
                if http_method not in available_method:
                    continue

                payload = endpoint.payload
                fields = await Field.objects.find(
                    {"model_id": {"filter": "exact", "value": payload.id}}
                )
                model = await PayloadGenerator(payload, fields).generate()

                api_spec["paths"].setdefault(path, {})
                api_spec["paths"][path][http_method] = await create_method_spec(
                    method=http_method,
                    handler_class=handler_class,
                    model=model,
                    model_name=handler_class.__name__,
                )
                all_params = await ApiParam.objects.find(
                    {"api_id": {"filter": "exact", "value": endpoint.id}}
                )
                async for param in all_params:
                    api_spec["paths"][path][http_method]["parameters"].append(
                        {
                            "name": param.name,
                            "in": param.location.value,
                            "required": param.required,
                            "schema": {"type": param.value_type.value},
                            "description": param.description,
                        }
                    )

        else:
            api_spec["paths"].setdefault(path, {})
            for method in available_method:
                checker_method = getattr(handler_class, f"is_{method}_overridden", None)
                if checker_method is None or not checker_method():
                    continue

                api_spec["paths"][path][method] = await create_method_spec(
                    method=method,
                    handler_class=handler_class,
                    model=model,
                    model_name=model.__name__ if model else handler_class.__name__,
                )

            if model:
                await api_spec["components"]["schemas"].update(get_schemas(model))

    security_schemes, security_requirements = create_security_schemes()
    api_spec["components"]["securitySchemes"].update(security_schemes)
    api_spec["security"].extend(security_requirements)
    return api_spec


async def create_method_spec(method, handler_class, model=None, model_name=None):

    method_spec = {
        "tags": ([f"{model_name} API"] if model else [f"{handler_class.__name__} API"]),
        "summary": f"{method} request for {model_name}",
        "description": f"This endpoint handles {method} requests.",
        "responses": {},
        "parameters": [],
        "requestBody": {
            "content": {},
        },
    }

    content_types = {
        "application/json",
        # "application/xml",
        # "multipart/form-data",
        # "application/x-www-form-urlencoded",
        # "text/plain",
    }

    if method in ["post", "put"] and model:
        method_spec["requestBody"] = {"content": {}, "required": True}
        for content_type in content_types:
            request_body_spec = await generate_schema_from_model(
                model, payload=True, content_type=content_type
            )
            method_spec["requestBody"]["content"][content_type] = {
                "schema": request_body_spec
            }

    if model:
        success_responses = await success_response_schema(model, method)
        method_spec["responses"].update(success_responses)
        error_responses = await error_response_schema()
        method_spec["responses"].update(error_responses)

    # Add parameters
    for param_type, param_spec in zip(
        ["path", "query", "header"],
        [path_params, query_params, header_params],
    ):
        for param_name, param_spec in param_spec.items():
            await add_parameter(
                method_spec,
                param_name,
                param_spec,
                param_type,
                method,
            )
    return method_spec
