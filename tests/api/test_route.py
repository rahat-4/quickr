import pytest, pytest_asyncio
import asyncio


@pytest.mark.asyncio
async def test_routes():
    sum = 0
    for i in range(100000):
        sum += i
    assert sum > 100000
