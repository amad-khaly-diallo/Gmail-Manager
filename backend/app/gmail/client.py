"""Accès à l'API Gmail. Ne jamais ajouter ici de fonction d'envoi."""

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from app.config import SCOPES, TOKEN_PATH


def service_gmail():
    if not TOKEN_PATH.exists():
        raise RuntimeError("token.json absent : lance `python connexion.py`")
    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if not creds.valid:
        creds.refresh(Request())
    return build("gmail", "v1", credentials=creds, cache_discovery=False)


def lister_non_lus(depuis: str) -> list[dict]:
    raise NotImplementedError


def appliquer_libelle(message_id: str, libelle: str) -> None:
    raise NotImplementedError


def creer_reponse_brouillon(message_id: str, texte: str) -> str:
    raise NotImplementedError
