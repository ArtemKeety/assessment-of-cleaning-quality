import pytest

from internal.repository.postgres.user import UserRepo
from internal.shemas import UserLogin


class FakeConn:
    def __init__(self, *, fetchrow_result=None, fetchval_result=None):
        self._fetchrow_result = fetchrow_result
        self._fetchval_result = fetchval_result
        self.fetchrow_calls = []
        self.fetchval_calls = []

    async def fetchrow(self, query, *args):
        self.fetchrow_calls.append((query, args))
        return self._fetchrow_result

    async def fetchval(self, query, *args):
        self.fetchval_calls.append((query, args))
        return self._fetchval_result


@pytest.mark.asyncio
async def test_get_user_returns_user_when_login_exists():
    repo = UserRepo(conn=FakeConn(fetchrow_result={
        "id": 1,
        "login": "test",
        "password": "hashed",
        "is_active": True,
    }))
    login = UserLogin(login="test", password="pass")

    user = await repo.get_user(login)

    assert user is not None
    assert user.id == 1
    assert user.login == "test"
    query, args = repo.conn.fetchrow_calls[0]
    assert "SELECT * FROM users" in query
    assert args == ("test",)


@pytest.mark.asyncio
async def test_get_user_returns_none_when_login_missing():
    repo = UserRepo(conn=FakeConn(fetchrow_result=None))
    login = UserLogin(login="missing", password="pass")

    user = await repo.get_user(login)

    assert user is None
    assert len(repo.conn.fetchrow_calls) == 1


@pytest.mark.asyncio
async def test_add_user_inserts_row_and_returns_id():
    repo = UserRepo(conn=FakeConn(fetchval_result=123))
    login = UserLogin(login="new", password="hashed")

    user_id = await repo.add_user(login)

    assert user_id == 123
    query, args = repo.conn.fetchval_calls[0]
    assert "insert into users" in query.lower()
    assert args == ("new", "hashed")


@pytest.mark.asyncio
async def test_del_user_marks_account_inactive():
    repo = UserRepo(conn=FakeConn(fetchval_result=42))

    await repo.del_user(42)

    query, args = repo.conn.fetchval_calls[0]
    assert "update users" in query.lower()
    assert args == (False, 42)
