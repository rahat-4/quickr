"""
Title: Add CRUD routes
Author: Mainul Islam Rahat
Datetime: 24-09-2024 11:55 am
dependencies: 
"""

from utils.router import Path, Group
from .views import *
from .core.database import DatabaseView, TestApi
from .inspector.views import (
    DbSQLinspectorView,
    SchemaTransformerView,
    CloneDatabaseView,
)
from request.api.openapi.routes import urls as openApi_url
from request.api.dynamic.views import AppModelView
from .constructor.views import ConstructorView, QueryBuilderView
from .if_condition.views import IfConditionView

from .dynamic.incoming import IncomingView

core_urls = [
    Path("/db", DatabaseView),
    Path("/test", TestApi),
    Path("/crud/{model}", AppModelView),
    Path("/clone", CloneDatabaseView),
    Path("/inspector", DbSQLinspectorView),
    Path("/transfer/schema", SchemaTransformerView),
    Path("/constructor/{model}", ConstructorView),
    Path("/query", QueryBuilderView),
    Path('/ifcondition-action', IfConditionView),
]

urls = [
    Path("/api/{tail:.+}", IncomingView),
    Group("/core", core_urls),
    Group("", openApi_url),
]

