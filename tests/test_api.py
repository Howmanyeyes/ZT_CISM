import pytest, asyncio
from httpx import AsyncClient
from app.api.main import app
from app.api.deps import pub
from app.core.db import engine, SessionLocal
from app.domain.models import Base

@pytest.fixture(scope="session", autouse=True)
def anyio_backend(): return "asyncio"

@pytest.fixture(autouse=True, scope="session")
async def _db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.mark.anyio
async def test_create_task(monkeypatch):
    # заглушим Rabbit
    async def fake_publish(*a, **k): return None
    pub.publish_task = fake_publish

    from app.api.main import app
    async with AsyncClient(app=app, base_url="http://test") as ac:
        resp = await ac.post("/api/v1/tasks", json={"title":"t1","priority":"HIGH"})
        assert resp.status_code == 201
        data = resp.json()
        assert data["title"] == "t1"
        sid = data["id"]
        s2 = await ac.get(f"/api/v1/tasks/{sid}/status")
        assert s2.status_code == 200
