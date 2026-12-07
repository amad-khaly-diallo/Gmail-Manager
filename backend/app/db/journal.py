"""Lecture et écriture dans Supabase.

Le client Python de Supabase est synchrone : chaque fonction l'exécute dans un
thread pour ne pas bloquer la boucle asyncio de l'agent. Toutes s'utilisent avec `await`.
"""

import asyncio
from datetime import datetime, timezone
from typing import Any

from app.db.supabase import get_supabase

TAILLE_MAX_RESULTAT = 2000


async def debut_passage() -> str:
    """Crée un passage « en_cours » et renvoie son id."""

    def _inserer():
        rep = get_supabase().table("passages").insert({}).execute()
        return rep.data[0]["id"]

    return await asyncio.to_thread(_inserer)


async def fin_passage(passage_id: str, statut: str, resume: str) -> None:
    def _maj():
        get_supabase().table("passages").update(
            {"statut": statut, "resume": resume, "fin": datetime.now(timezone.utc).isoformat()}
        ).eq("id", passage_id).execute()

    await asyncio.to_thread(_maj)


async def dernier_passage_reussi() -> str | None:
    """Date de début (ISO 8601) du dernier passage réussi, ou None s'il n'y en a pas.

    On prend le début et non la fin : un mail arrivé pendant le passage sera repris au suivant.
    """

    def _lire():
        rep = (
            get_supabase().table("passages").select("debut")
            .eq("statut", "reussi").order("debut", desc=True).limit(1).execute()
        )
        return rep.data[0]["debut"] if rep.data else None

    return await asyncio.to_thread(_lire)


async def enregistrer_action(passage_id: str, outil: str, entree: dict[str, Any], resultat: str) -> None:
    """Ajoute une ligne au journal. `resultat` est tronqué à 2000 caractères."""

    def _inserer():
        get_supabase().table("journal").insert({
            "passage_id": passage_id,
            "outil": outil,
            "entree": entree,
            "resultat": resultat[:TAILLE_MAX_RESULTAT],
        }).execute()

    await asyncio.to_thread(_inserer)
