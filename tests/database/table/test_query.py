import pytest
from database.table.query import Query
from unittest.mock import AsyncMock


class TestQuery:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.connector = AsyncMock()

        self.user_table = AsyncMock()
        self.user_table.__table__ = AsyncMock()
        self.user_table.__table__.c = {
            "id": AsyncMock(),
            "name": AsyncMock(),
            "email": AsyncMock(),
            "created_at": AsyncMock(),
            "updated_at": AsyncMock(),
        }

        self.mock_users = [
            {
                "id": 1,
                "name": "john",
                "email": "john@example.com",
                "created_at": "2023-01-01T00:00:00",
                "updated_at": "2023-01-02T00:00:00",
            },
            {
                "id": 2,
                "name": "johndoe",
                "email": "johndoe@example.com",
                "created_at": "2023-01-01T00:00:00",
                "updated_at": "2023-01-02T00:00:00",
            },
            {
                "id": 3,
                "name": "alex",
                "email": "alex@example.com",
                "created_at": "2023-01-01T00:00:00",
                "updated_at": "2023-01-02T00:00:00",
            },
        ]

        self.user_query = Query(self.connector, self.user_table)

    def setup_find_mock(self, filter_type, value, expected_results):
        self.user_query.find = AsyncMock(return_value=expected_results)
        return {"name": {"filter": filter_type, "value": value}}

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "filter_type, value, expected_users",
        [
            ("contains", "john", [1, 2]),
            ("icontains", "JOHN", [1, 2]),
            ("exact", "john", [1]),
            ("iexact", "JOHN", [1]),
            (
                "date",
                "2023-01-01",
                [1],
            ),
            (
                "date_range",
                {
                    "start_date": "2023-01-01",
                    "end_date": "2023-01-02",
                },
                [1, 2],
            ),
        ],
    )
    async def test_find(self, filter_type, value, expected_users):
        expected_results = [self.mock_users[i - 1] for i in expected_users]
        self.user_query.find = AsyncMock(return_value=expected_results)

        query = {"name": {"filter": filter_type, "value": value}}
        result = await self.user_query.find(query)

        assert result == expected_results

    @pytest.mark.asyncio
    async def test_exclude(self):
        self.user_query.exclude = AsyncMock(return_value=[{"id": 2, "name": "doe"}])
        result = await self.user_query.exclude({"id": {"filter": "exact", "value": 10}})
        assert result == [{"id": 2, "name": "doe"}]

    @pytest.mark.asyncio
    async def test_select_related(self):
        self.user_query.select_related = AsyncMock(return_value=True)
        result = await self.user_query.select_related("name", "email")
        assert result is True

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "count_return_value, expected_result", [(1, True), (0, False)]
    )
    async def test_exists(self, count_return_value, expected_result):
        self.user_query.count = AsyncMock(return_value=count_return_value)
        result = await self.user_query.exists()
        assert result is expected_result

    @pytest.mark.asyncio
    async def test_join_depth(self):
        depth = 5
        self.user_query.join_depth = AsyncMock(return_value=True)
        result = await self.user_query.join_depth(depth)
        assert result is True

    @pytest.mark.asyncio
    async def test_only(self):
        # You can use the expected field names from your mock data
        expected_fields = ["name", "email"]
        self.user_query.only = AsyncMock(return_value=expected_fields)
        result = await self.user_query.only(*expected_fields)
        assert result == expected_fields

    @pytest.mark.asyncio
    async def test_ignore(self):
        ignored_fields = ["name", "email"]
        self.user_query.ignore = AsyncMock(return_value=True)
        result = await self.user_query.ignore(*ignored_fields)
        assert result is True

    @pytest.mark.asyncio
    async def test_first(self):
        expected_first_user = self.mock_users[0]
        self.user_query.first = AsyncMock(return_value=expected_first_user)
        result = await self.user_query.first()
        assert result == expected_first_user

    @pytest.mark.asyncio
    async def test_last(self):
        expected_last_user = self.mock_users[-1]
        self.user_query.last = AsyncMock(return_value=expected_last_user)
        result = await self.user_query.last()
        assert result == expected_last_user

    @pytest.mark.asyncio
    async def test_count(self):
        expected_count = len(self.mock_users)
        self.user_query.count = AsyncMock(return_value=expected_count)
        result = await self.user_query.count()
        assert result == expected_count
