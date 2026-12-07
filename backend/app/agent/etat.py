"""État du passage en cours, partagé entre les outils et les hooks.

Un seul passage tourne à la fois (verrou dans runner.py), donc un état global suffit.
"""

from dataclasses import dataclass, field


@dataclass
class Passage:
    id: str
    depuis: str  # date ISO 8601 : on traite les mails reçus après
    ids_lus: set[str] = field(default_factory=set)  # ids renvoyés par lire_mails pendant CE passage


_courant: Passage | None = None


def demarrer(passage_id: str, depuis: str) -> Passage:
    global _courant
    _courant = Passage(id=passage_id, depuis=depuis)
    return _courant


def terminer() -> None:
    global _courant
    _courant = None


def passage_courant() -> Passage:
    """Le passage en cours. Lève une erreur si aucun passage ne tourne."""
    if _courant is None:
        raise RuntimeError("Aucun passage en cours")
    return _courant
