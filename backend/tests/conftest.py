import pytest

from app.agent import etat


@pytest.fixture
def passage():
    """Un passage en cours, avec le mail « lu1 » déjà lu."""
    p = etat.demarrer("passage-test", "2026-12-07T10:00:00+00:00")
    p.ids_lus.add("lu1")
    yield p
    etat.terminer()
