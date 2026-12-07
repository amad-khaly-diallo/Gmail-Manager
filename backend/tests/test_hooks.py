"""Tests de TES hooks (app/agent/hooks.py). Supabase est simulé."""

import asyncio
from unittest.mock import AsyncMock

from app.agent import hooks


def pre(message_id):
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": "mcp__gmail__creer_brouillon",
        "tool_input": {"message_id": message_id, "texte": "ok", "raison": "x"},
    }


def test_brouillon_refuse_si_mail_non_lu(passage):
    rep = asyncio.run(hooks.verifier_brouillon(pre("inconnu"), "t1", None))
    sortie = rep["hookSpecificOutput"]
    assert sortie["hookEventName"] == "PreToolUse"
    assert sortie["permissionDecision"] == "deny"
    assert sortie["permissionDecisionReason"]


def test_brouillon_autorise_si_mail_lu(passage):
    assert asyncio.run(hooks.verifier_brouillon(pre("lu1"), "t1", None)) == {}


def test_journaliser_enregistre_l_action(passage, monkeypatch):
    faux = AsyncMock()
    monkeypatch.setattr(hooks, "enregistrer_action", faux)
    entree = {"message_id": "lu1", "libelle": "Pub", "raison": "newsletter"}
    data = {
        "hook_event_name": "PostToolUse",
        "tool_name": "mcp__gmail__ajouter_libelle",
        "tool_input": entree,
        "tool_response": [{"type": "text", "text": "Libellé Pub appliqué"}],
    }

    assert asyncio.run(hooks.journaliser(data, "t1", None)) == {}

    kw = faux.await_args.kwargs
    assert kw["passage_id"] == passage.id
    assert kw["outil"] == "mcp__gmail__ajouter_libelle"
    assert kw["entree"] == entree
    assert "Libellé Pub appliqué" in kw["resultat"]


def test_journaliser_ne_plante_pas_si_supabase_tombe(passage, monkeypatch):
    monkeypatch.setattr(hooks, "enregistrer_action", AsyncMock(side_effect=RuntimeError("down")))
    data = {"tool_name": "x", "tool_input": {}, "tool_response": "ok"}
    assert asyncio.run(hooks.journaliser(data, "t1", None)) == {}
