import pytest, pytest_asyncio
from database.datadb.connector import PostgreSQLConnector, MySQLConnector


@pytest.mark.asyncio
async def test_postgresql_connector():
    connector = PostgreSQLConnector(
        "postgres", "postgres", "localhost", 5432, "postgres"
    )
    connected, message = await connector.check_connection()
    assert connected == False


@pytest.mark.asyncio
async def test_postgresql_connector1():
    connector = PostgreSQLConnector(
        "postgres", "postgres", "localhost", 5432, "postgres1"
    )
    connected, message = await connector.check_connection()
    assert connected == False


@pytest.mark.asyncio
async def test_mysql_connector():
    connector = MySQLConnector("postgres", "postgres", "localhost", 5433, "postgres")
    connected, message = await connector.check_connection()
    assert connected == False
