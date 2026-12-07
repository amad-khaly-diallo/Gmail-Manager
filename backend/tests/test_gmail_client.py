"""Tests de TES fonctions Gmail (app/gmail/client.py). Gmail est simulé : rien n'est envoyé."""

import base64
import email
from datetime import datetime
from unittest.mock import MagicMock

import pytest

from app.gmail import client


def _msg(mid, de, objet, extrait="extrait", **autres):
    entetes = [{"name": "From", "value": de}, {"name": "Subject", "value": objet}]
    entetes += [{"name": k, "value": v} for k, v in autres.items()]
    return {"id": mid, "threadId": "t-" + mid, "snippet": extrait, "payload": {"headers": entetes}}


@pytest.fixture
def svc(monkeypatch):
    s = MagicMock()
    monkeypatch.setattr(client, "service_gmail", lambda: s)
    monkeypatch.setattr(client, "_ids_libelles", {}, raising=False)  # vide ton cache s'il existe
    return s


def test_lister_non_lus(svc):
    msgs = {"a": _msg("a", "Paul <paul@x.fr>", "Stage"), "b": _msg("b", "Pub <pub@y.com>", "Promo")}
    svc.users().messages().list().execute.return_value = {"messages": [{"id": "a"}, {"id": "b"}]}
    svc.users().messages().get.side_effect = lambda **kw: MagicMock(
        execute=MagicMock(return_value=msgs[kw["id"]])
    )

    depuis = "2026-12-07T10:00:00+00:00"
    mails = client.lister_non_lus(depuis)

    assert mails == [
        {"id": "a", "de": "Paul <paul@x.fr>", "objet": "Stage", "extrait": "extrait"},
        {"id": "b", "de": "Pub <pub@y.com>", "objet": "Promo", "extrait": "extrait"},
    ]
    q = svc.users().messages().list.call_args.kwargs["q"]
    assert "is:unread" in q
    assert f"after:{int(datetime.fromisoformat(depuis).timestamp())}" in q


def test_lister_non_lus_sans_resultat(svc):
    svc.users().messages().list().execute.return_value = {"resultSizeEstimate": 0}
    assert client.lister_non_lus("2026-12-07T10:00:00+00:00") == []


def test_appliquer_libelle_refuse_un_libelle_inconnu(svc):
    with pytest.raises(ValueError):
        client.appliquer_libelle("a", "Spam")
    svc.users().messages().modify.assert_not_called()


def test_appliquer_libelle_existant(svc):
    svc.users().labels().list().execute.return_value = {
        "labels": [{"id": "INBOX", "name": "INBOX"}, {"id": "Label_1", "name": "Urgent"}]
    }
    client.appliquer_libelle("a", "Urgent")
    kw = svc.users().messages().modify.call_args.kwargs
    assert kw["id"] == "a"
    assert kw["body"]["addLabelIds"] == ["Label_1"]


def test_appliquer_libelle_cree_le_libelle_absent(svc):
    svc.users().labels().list().execute.return_value = {"labels": []}
    svc.users().labels().create().execute.return_value = {"id": "Label_9", "name": "Candidature"}
    client.appliquer_libelle("a", "Candidature")
    assert svc.users().messages().modify.call_args.kwargs["body"]["addLabelIds"] == ["Label_9"]


def test_brouillon_repond_a_l_expediteur_dans_le_fil(svc):
    svc.users().messages().get().execute.return_value = _msg(
        "a", "Paul <paul@x.fr>", "Stage", **{"Message-ID": "<m1@x.fr>"}
    )
    svc.users().drafts().create().execute.return_value = {"id": "r-1"}

    assert client.creer_reponse_brouillon("a", "Merci, je regarde.") == "r-1"

    body = svc.users().drafts().create.call_args.kwargs["body"]
    assert body["message"]["threadId"] == "t-a"
    rep = email.message_from_bytes(base64.urlsafe_b64decode(body["message"]["raw"]))
    assert rep["To"] == "Paul <paul@x.fr>"
    assert rep["Subject"] == "Re: Stage"
    assert rep["In-Reply-To"] == "<m1@x.fr>"
    assert "Merci, je regarde." in rep.get_payload()
    svc.users().messages().send.assert_not_called()
    svc.users().drafts().send.assert_not_called()


def test_brouillon_ne_double_pas_le_re(svc):
    svc.users().messages().get().execute.return_value = _msg("a", "p@x.fr", "Re: Stage")
    svc.users().drafts().create().execute.return_value = {"id": "r-1"}
    client.creer_reponse_brouillon("a", "ok")
    raw = svc.users().drafts().create.call_args.kwargs["body"]["message"]["raw"]
    assert email.message_from_bytes(base64.urlsafe_b64decode(raw))["Subject"] == "Re: Stage"
