from fastapi.testclient import TestClient

from app import main
from app.agent.runner import PassageDejaEnCours
from app.config import get_settings

client = TestClient(main.app)


def test_health():
    assert client.get("/health").status_code == 200


def test_agent_refuse_sans_secret():
    assert client.post("/agent").status_code == 401


def test_agent_refuse_un_mauvais_secret():
    assert client.post("/agent", headers={"X-Agent-Secret": "faux"}).status_code == 401


def test_agent_409_si_passage_en_cours(monkeypatch):
    async def occupe():
        raise PassageDejaEnCours

    monkeypatch.setattr(main, "lancer_passage", occupe)
    monkeypatch.setattr(get_settings(), "agent_secret", "bon")
    rep = client.post("/agent", headers={"X-Agent-Secret": "bon"})
    assert rep.status_code == 409
