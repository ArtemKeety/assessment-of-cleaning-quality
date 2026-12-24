from types import SimpleNamespace

from fastapi import FastAPI

from database.async_psql import get_session
from database.async_redis import RedisDb
from internal.middleware import get_header_data, user_identy
from internal.router.dependecies import layer


class FakeRedis:
    def __init__(self):
        self.deleted_keys = []
        self.storage = {}

    async def delete(self, key: str):
        self.deleted_keys.append(key)
        self.storage.pop(key, None)

    async def add_client_data(self, key: str, value: dict, exp: int = 0):
        self.storage[key] = value

    async def get_client_data(self, key: str):
        return self.storage.get(key)

    async def new_expire(self, key: str, exp: int = 0):
        return None


class FakeService:
    """Minimal service namespace for router tests."""

    def __init__(self, *, user=None, flat=None, report=None):
        self.User = user or SimpleNamespace()
        self.Flat = flat or SimpleNamespace()
        self.Report = report or SimpleNamespace()


class AppFactory:
    def __init__(
        self,
        *,
        routers=None,
        fake_redis: FakeRedis | None = None,
        header_agent: str = "pytest-agent",
        session: str = "sess-123",
        user_id: int = 42,
        service: FakeService | None = None,
        db_conn_factory=None,
    ):
        self.routers = routers
        self.fake_redis = fake_redis or FakeRedis()
        self.header_agent = header_agent
        self.session = session
        self.user_id = user_id
        self.service = service or FakeService()
        self.db_conn_factory = db_conn_factory or (lambda: object())

    def build(self) -> FastAPI:
        app = FastAPI()

        if self.routers is not None:
            if isinstance(self.routers, (list, tuple)):
                for r in self.routers:
                    app.include_router(r)
            else:
                app.include_router(self.routers)

        async def override_get_header_data():
            return self.header_agent

        async def override_user_identy():
            return {
                "id": self.user_id,
                "agent": self.header_agent,
                "session": self.session,
            }

        async def override_db_conn():
            return self.db_conn_factory()

        async def override_redis_conn():
            return self.fake_redis

        async def override_layer():
            return self.service

        app.dependency_overrides[get_header_data] = override_get_header_data
        app.dependency_overrides[user_identy] = override_user_identy
        app.dependency_overrides[get_session] = override_db_conn
        app.dependency_overrides[RedisDb.from_request_conn] = override_redis_conn
        app.dependency_overrides[layer] = override_layer

        return app


def override_route_dependency(app: FastAPI, path: str, method: str, name: str, override_callable):
    """Replace a named Depends(...) on a route by parameter name."""
    method = method.upper()
    route = None
    for r in app.routes:
        if getattr(r, "path", None) == path and method in getattr(r, "methods", set()):
            route = r
            break
    assert route is not None, f"Route {method} {path} not found"

    for dep in route.dependant.dependencies:
        if dep.name == name:
            app.dependency_overrides[dep.call] = override_callable
            return dep.call

    raise AssertionError(f"Dependency '{name}' not found on {method} {path}")


def override_unnamed_dependencies(app: FastAPI, path: str, method: str, *override_callables):
    """Replace unnamed decorator dependencies (e.g. CustomRateLimit) in order."""
    method = method.upper()
    route = None
    for r in app.routes:
        if getattr(r, "path", None) == path and method in getattr(r, "methods", set()):
            route = r
            break
    assert route is not None, f"Route {method} {path} not found"

    unnamed = [d for d in route.dependant.dependencies if d.name is None]
    assert len(unnamed) >= len(override_callables), (
        f"Expected at least {len(override_callables)} unnamed deps, got {len(unnamed)}"
    )
    for dep, override in zip(unnamed, override_callables):
        app.dependency_overrides[dep.call] = override
