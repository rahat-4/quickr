query_params = {
    "id": {
        "type": "integer",
        "required": {
            "get": False,
            "put": True,
            "delete": True,
        },
        "description": "",
    },
    "limit": {
        "type": "integer",
        "required": {"get": False},
    },
    "search": {
        "type": "string",
        "required": None,
    },
    "depth": {"type": "string", "required": {"get": False}},
}

header_params = {
    "Authorization": {"type": "string", "required": None, "description": ""},
    "X-Api-Key": {
        "type": "string",
        "required": False,
        "description": "API Key for access",
        "security": True,
    },
}

path_params = {
    "user_id": {
        "type": "string",
        "required": {},
    },
    "item_id": {
        "type": "string",
        "required": {},
    },
}
