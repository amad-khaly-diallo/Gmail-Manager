"""Accès à l'API Gmail. Ne jamais ajouter ici de fonction d'envoi.

Ces fonctions sont synchrones (la librairie Google l'est). Les outils de l'agent
les appelleront avec `await asyncio.to_thread(...)`.

Pour essayer sur ta vraie boîte : `uv run essai_gmail.py lister`
Pour vérifier avec les tests :    `uv run pytest tests/test_gmail_client.py`

Doc de l'API : https://developers.google.com/workspace/gmail/api/reference/rest
Toutes les requêtes suivent le même schéma :
    service.users().messages().list(userId="me", ...).execute()
`.execute()` envoie vraiment la requête et renvoie un dict.
"""

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from app.config import LIBELLES, SCOPES, TOKEN_PATH

MAX_MAILS = 20


def service_gmail():
    """Déjà écrit : renvoie un client Gmail authentifié avec token.json."""
    if not TOKEN_PATH.exists():
        raise RuntimeError("token.json absent : lance `uv run connexion.py`")
    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if not creds.valid:
        creds.refresh(Request())
    return build("gmail", "v1", credentials=creds, cache_discovery=False)


def lister_non_lus(depuis: str) -> list[dict]:
    """Renvoie les mails non lus de la boîte de réception reçus après `depuis`.

    `depuis` : date ISO 8601, par ex. "2026-12-07T10:00:00+00:00".
    Renvoie au plus 20 dicts : {"id", "de", "objet", "extrait"}.

    À TOI DE CODER :

    1. Convertir `depuis` en timestamp Unix (secondes, entier) :
           datetime.fromisoformat(depuis).timestamp()
       Gmail accepte `after:<timestamp>` dans sa recherche, à la seconde près.
       (`after:2026/12/07` existe aussi, mais à la journée près : pas assez fin.)

    2. Chercher les ids avec la même syntaxe que la barre de recherche Gmail :
           service.users().messages().list(
               userId="me", q=f"is:unread in:inbox after:{ts}", maxResults=MAX_MAILS
           ).execute()
       La réponse ressemble à {"messages": [{"id": ..., "threadId": ...}, ...]}.
       Attention : la clé "messages" est ABSENTE s'il n'y a aucun résultat
       → utilise .get("messages", []).

    3. Pour chaque id, récupérer les en-têtes et l'extrait sans le corps complet :
           service.users().messages().get(
               userId="me", id=..., format="metadata", metadataHeaders=["From", "Subject"]
           ).execute()
       - L'extrait est dans msg["snippet"] (≈ 200 caractères, déjà en texte brut).
       - Les en-têtes sont dans msg["payload"]["headers"], une LISTE de
         {"name": "From", "value": "Paul <paul@x.fr>"}. Écris une petite fonction
         `_entete(msg, "From")` qui cherche par nom, sans tenir compte de la casse,
         et renvoie "" si l'en-tête manque (ça arrive).

    4. Renvoyer la liste des dicts. Ne fais PAS d'échappement ici : c'est le rôle
       de l'outil lire_mails, qui fabrique le texte montré à l'agent.
    """
    raise NotImplementedError


def appliquer_libelle(message_id: str, libelle: str) -> None:
    """Ajoute le libellé `libelle` au mail `message_id`.

    À TOI DE CODER :

    1. Si `libelle` n'est pas dans LIBELLES → lever ValueError.
       C'est la deuxième barrière : l'outil vérifie aussi, mais cette fonction
       doit rester sûre même appelée d'ailleurs.

    2. Gmail n'applique pas un libellé par son nom mais par son ID (ex. "Label_12").
       Il faut donc trouver l'ID :
           service.users().labels().list(userId="me").execute()
       → {"labels": [{"id": "Label_12", "name": "Urgent", ...}, ...]}
       Si le libellé n'existe pas encore dans ta boîte, le créer :
           service.users().labels().create(userId="me", body={"name": libelle}).execute()
       → renvoie le libellé créé, avec son "id".
       Bonus : garder les ids dans un dict au niveau du module (`_ids_libelles = {}`)
       pour ne pas refaire `list` à chaque mail.

    3. Appliquer le libellé :
           service.users().messages().modify(
               userId="me", id=message_id, body={"addLabelIds": [label_id]}
           ).execute()
       Ne retire PAS "UNREAD" : c'est toi qui dois voir le mail comme non lu.
    """
    raise NotImplementedError


def creer_reponse_brouillon(message_id: str, texte: str) -> str:
    """Crée un brouillon de réponse à l'expéditeur de `message_id`, dans le même fil.
    Renvoie l'id du brouillon.

    C'EST LA FONCTION LA PLUS SENSIBLE : le destinataire vient du mail d'origine,
    JAMAIS d'un paramètre. Ne lui ajoute aucun paramètre « destinataire ».

    À TOI DE CODER :

    1. Lire le mail d'origine :
           service.users().messages().get(
               userId="me", id=message_id, format="metadata",
               metadataHeaders=["From", "Subject", "Message-ID", "References"],
           ).execute()
       Tu en tires : From, Subject, Message-ID, References, et msg["threadId"].

    2. Construire la réponse avec la librairie standard :
           from email.message import EmailMessage
           rep = EmailMessage()
           rep["To"] = <From du mail d'origine>
           rep["Subject"] = "Re: " + objet   (sauf si l'objet commence déjà par "Re:")
           rep["In-Reply-To"] = <Message-ID d'origine>
           rep["References"] = <References d'origine> + " " + <Message-ID>  (strip à la fin)
           rep.set_content(texte)
       In-Reply-To et References font que Gmail range le brouillon dans le bon fil.

    3. Encoder en base64 « URL-safe », comme l'exige l'API :
           raw = base64.urlsafe_b64encode(rep.as_bytes()).decode()

    4. Créer le brouillon (PAS `messages().send`, PAS `drafts().send`) :
           service.users().drafts().create(
               userId="me", body={"message": {"raw": raw, "threadId": thread_id}}
           ).execute()
       → renvoie {"id": "r-123...", ...} : retourner cet id.
    """
    raise NotImplementedError
