import asyncio

import pytest

from app.agent import etat, runner


@pytest.fixture
def db(monkeypatch):
    appels = {}

    async def debut():
        return "p1"

    async def fin(pid, statut, resume):
        appels["fin"] = (pid, statut, resume)

    async def dernier():
        return "2026-12-07T09:00:00+00:00"

    monkeypatch.setattr(runner, "debut_passage", debut)
    monkeypatch.setattr(runner, "fin_passage", fin)
    monkeypatch.setattr(runner, "dernier_passage_reussi", dernier)
    return appels


def test_passage_reussi(db, monkeypatch):
    vu = {}

    async def agent(depuis):
        vu["etat"] = etat.passage_courant()
        return "3 mails"

    monkeypatch.setattr(runner, "_executer_agent", agent)
    res = asyncio.run(runner.lancer_passage())

    assert res == {"passage_id": "p1", "depuis": "2026-12-07T09:00:00+00:00", "resume": "3 mails"}
    assert vu["etat"].id == "p1"
    assert db["fin"] == ("p1", "reussi", "3 mails")
    with pytest.raises(RuntimeError):
        etat.passage_courant()  # l'état est vidé après le passage


def test_passage_en_echec(db, monkeypatch):
    async def agent(depuis):
        raise ValueError("boum")

    monkeypatch.setattr(runner, "_executer_agent", agent)
    with pytest.raises(ValueError):
        asyncio.run(runner.lancer_passage())

    assert db["fin"][1] == "echec"
    with pytest.raises(RuntimeError):
        etat.passage_courant()


def test_premier_passage_remonte_un_jour(db, monkeypatch):
    async def aucun():
        return None

    async def agent(depuis):
        return depuis

    monkeypatch.setattr(runner, "dernier_passage_reussi", aucun)
    monkeypatch.setattr(runner, "_executer_agent", agent)
    assert asyncio.run(runner.lancer_passage())["depuis"]


def test_deux_passages_simultanes(db, monkeypatch):
    async def agent(depuis):
        await asyncio.sleep(0.05)
        return "ok"

    monkeypatch.setattr(runner, "_executer_agent", agent)

    async def deux():
        return await asyncio.gather(
            runner.lancer_passage(), runner.lancer_passage(), return_exceptions=True
        )

    resultats = asyncio.run(deux())
    assert sum(isinstance(r, runner.PassageDejaEnCours) for r in resultats) == 1
