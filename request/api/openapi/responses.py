from .validate_fields import generate_schema_from_model


async def success_response_schema(model, method, content_type="application/json"):
    schema = (
        await generate_schema_from_model(
            model, payload=False, content_type=content_type
        )
        if model
        else {"type": "object"}
    )

    responses = {}

    if method in ["get", "put"]:
        responses["200"] = {
            "description": "Successful response",
            "content": {
                content_type: {
                    "schema": schema,
                },
            },
        }

    if method == "post":
        responses["201"] = {
            "description": "Object created successfully",
            "content": {
                content_type: {
                    "schema": schema,
                },
            },
        }
    if method == "delete":
        responses["204"] = {
            "description": "No Content",
        }

    return responses


async def error_response_schema():
    responses = {
        "400": {
            "description": "Invalid request",
            "content": {
                "application/json": {
                    "schema": {
                        "type": "object",
                        "properties": {"errors": {"type": "object"}},
                    }
                }
            },
        },
        "404": {
            "description": "Not Found",
            "content": {
                "application/json": {
                    "schema": {
                        "type": "object",
                        "properties": {
                            "errors": {
                                "type": "object",
                                "properties": {"detail": {"type": "string"}},
                            }
                        },
                    },
                },
            },
        },
        "500": {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "schema": {
                        "type": "object",
                        "properties": {
                            "errors": {
                                "type": "object",
                                "properties": {"detail": {"type": "string"}},
                            }
                        },
                    },
                },
            },
        },
    }
    return responses
