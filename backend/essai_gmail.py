"""Essaie tes fonctions Gmail sur ta vraie boîte, sans l'agent.

    uv run essai_gmail.py lister                    # lecture seule
    uv run essai_gmail.py libeller <message_id> Pub
    uv run essai_gmail.py brouillon <message_id> "Merci, je regarde ça."
"""

import argparse
from datetime import datetime, timedelta, timezone

from app.gmail.client import appliquer_libelle, creer_reponse_brouillon, lister_non_lus

p = argparse.ArgumentParser()
sous = p.add_subparsers(dest="cmd", required=True)
sous.add_parser("lister")
l = sous.add_parser("libeller")
l.add_argument("message_id")
l.add_argument("libelle")
b = sous.add_parser("brouillon")
b.add_argument("message_id")
b.add_argument("texte")
args = p.parse_args()

if args.cmd == "lister":
    depuis = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
    for m in lister_non_lus(depuis):
        print(f"{m['id']}  {m['de']}\n    {m['objet']}\n    {m['extrait'][:100]}\n")
elif args.cmd == "libeller":
    appliquer_libelle(args.message_id, args.libelle)
    print("Libellé appliqué")
else:
    print("Brouillon créé :", creer_reponse_brouillon(args.message_id, args.texte))
