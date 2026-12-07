from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").status_code == 200


def test_agent_refuse_sans_secret():
    assert client.post("/agent").status_code == 401


def test_agent_refuse_un_mauvais_secret():
    assert client.post("/agent", headers={"X-Agent-Secret": "faux"}).status_code == 401
