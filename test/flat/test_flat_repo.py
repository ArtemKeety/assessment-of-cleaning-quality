import pytest

from internal.middleware import CustomHTTPException
from internal.repository.postgres.flat import FlatRepo
from internal.shemas import Flat, FullFlat, Pagination


class FakeUploadFile:
    def __init__(self, filename: str):
        self.filename = filename


class FakePrepared:
    def __init__(self):
        self.calls = []

    async def fetchval(self, *args):
        self.calls.append(args)
        return True


class FakeConn:
    def __init__(self, *, fetchval_result=None, fetch_result=None, prepared=None):
        self._fetchval_result = fetchval_result
        self._fetch_result = fetch_result
        self._prepared = prepared or FakePrepared()
        self.fetchval_calls = []
        self.fetch_calls = []
        self.prepare_calls = []
        self.execute_calls = []

    async def fetchval(self, query, *args):
        self.fetchval_calls.append((query, args))
        return self._fetchval_result

    async def fetch(self, query, *args):
        self.fetch_calls.append((query, args))
        return self._fetch_result

    async def prepare(self, query):
        self.prepare_calls.append(query)
        return self._prepared

    async def execute(self, query, *args):
        self.execute_calls.append((query, args))


@pytest.fixture(autouse=True)
def disable_babel(monkeypatch):
    import internal.repository.postgres.flat as flat_repo_module
    monkeypatch.setattr(flat_repo_module, "_", lambda s: s)


@pytest.fixture
def pages():
    return Pagination(page=1, volume=10)


@pytest.mark.asyncio
async def test_add_flat_inserts_row_and_returns_id():
    repo = FlatRepo(conn=FakeConn(fetchval_result=123))
    preview = FakeUploadFile("preview.jpg")

    flat_id = await repo.add_flat("My flat", user_id=42, preview=preview)

    assert flat_id == 123
    query, args = repo.conn.fetchval_calls[0]
    assert "INSERT INTO flat" in query
    assert args == ("My flat", 42, "preview.jpg")


@pytest.mark.asyncio
async def test_add_flat_raises_when_insert_returns_nothing():
    repo = FlatRepo(conn=FakeConn(fetchval_result=None))
    preview = FakeUploadFile("preview.jpg")

    with pytest.raises(CustomHTTPException) as exc:
        await repo.add_flat("My flat", user_id=42, preview=preview)

    assert exc.value.status_code == 501
    assert "Error adding flat" in str(exc.value.detail)


@pytest.mark.asyncio
async def test_add_flat_photo_inserts_each_file():
    prepared = FakePrepared()
    repo = FlatRepo(conn=FakeConn(prepared=prepared))
    photos = [FakeUploadFile("1.jpg"), FakeUploadFile("2.jpg")]

    await repo.add_flat_photo(photos=photos, flat_id=10)

    assert len(repo.conn.prepare_calls) == 1
    assert "INSERT INTO photo" in repo.conn.prepare_calls[0]
    assert prepared.calls == [("1.jpg", 10), ("2.jpg", 10)]


@pytest.mark.asyncio
async def test_delete_flat_runs_delete_query():
    repo = FlatRepo(conn=FakeConn(fetchval_result=10))

    await repo.delete(flat_id=10)

    query, args = repo.conn.fetchval_calls[0]
    assert "DELETE FROM flat" in query
    assert args == (10,)


@pytest.mark.asyncio
async def test_all_returns_list_of_flats_for_user(pages):
    repo = FlatRepo(conn=FakeConn(fetch_result=[
        {"id": 1, "name": "A", "preview": "a.jpg"},
        {"id": 2, "name": "B", "preview": "b.jpg"},
    ]))

    result = await repo.all(user_id=42, pages=pages)

    assert len(result) == 2
    assert isinstance(result[0], Flat)
    assert result[0].name == "A"
    query, args = repo.conn.fetch_calls[0]
    assert "SELECT id, name, preview FROM flat" in query
    assert args == (42, pages.volume, pages.offset)


@pytest.mark.asyncio
async def test_all_returns_empty_list_when_user_has_no_flats(pages):
    repo = FlatRepo(conn=FakeConn(fetch_result=[]))

    result = await repo.all(user_id=42, pages=pages)

    assert result == []


@pytest.mark.asyncio
async def test_get_id_returns_flat_photos():
    repo = FlatRepo(conn=FakeConn(fetch_result=[
        {"id": 10, "path": "1.jpg"},
        {"id": 11, "path": "2.jpg"},
    ]))

    result = await repo.get_id(flat_id=5)

    assert len(result) == 2
    assert isinstance(result[0], FullFlat)
    assert result[0].path == "1.jpg"
    query, args = repo.conn.fetch_calls[0]
    assert "join photo" in query.lower()
    assert args == (5,)


@pytest.mark.asyncio
async def test_get_id_raises_when_flat_has_no_photos():
    repo = FlatRepo(conn=FakeConn(fetch_result=[]))

    with pytest.raises(CustomHTTPException) as exc:
        await repo.get_id(flat_id=999)

    assert exc.value.status_code == 404
    assert "Flat data not found" in str(exc.value.detail)


@pytest.mark.asyncio
async def test_count_returns_number_of_user_flats():
    repo = FlatRepo(conn=FakeConn(fetchval_result=7))

    result = await repo.count(user_id=42)

    assert result == 7
    query, args = repo.conn.fetchval_calls[0]
    assert "select count(*) from flat" in query.lower()
    assert args == (42,)


@pytest.mark.asyncio
async def test_lock_acquires_advisory_transaction_lock():
    repo = FlatRepo(conn=FakeConn())

    await repo.lock(key=55)

    query, args = repo.conn.execute_calls[0]
    assert "pg_advisory_xact_lock" in query
    assert args == (55,)
