# Gmail-Manager

Agent qui trie les mails Gmail et prépare des brouillons. Il n'envoie jamais rien.
Détails : [cahier-de-charge.md](cahier-de-charge.md).

## Structure

```
backend/
  app/main.py       POST /agent (protégé par secret), GET /health
  app/agent/        prompt, outils MCP, hooks, lancement
  app/gmail/        appels à l'API Gmail
  app/db/           client Supabase
  connexion.py      autorisation OAuth, crée token.json
  tests/
dashboard/          Next.js
supabase/migrations table journal
```

## Installation

1. **Google Cloud** : activer l'API Gmail, créer un identifiant OAuth « Application de bureau »,
   enregistrer le fichier sous `backend/credentials.json`.
2. **Supabase** : exécuter le SQL de `supabase/migrations/`.
3. **Backend** :
   ```bash
   cd backend
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env      # puis remplir
   python connexion.py
   uvicorn app.main:app --reload
   pytest
   ```
4. **Dashboard** :
   ```bash
   cd dashboard
   npm install
   cp .env.example .env.local   # puis remplir
   npm run dev
   ```

Le dashboard n'a pas d'authentification : le garder en local tant qu'il n'y en a pas.

## Appel depuis n8n

`POST /agent` toutes les heures avec le header `X-Agent-Secret`.
Un n8n en ligne a besoin d'un tunnel (ngrok, Cloudflare Tunnel) pour joindre localhost.

## Reste à faire

- [ ] `app/gmail/client.py` : lire, libeller, créer un brouillon
- [ ] `app/agent/tools.py` : les trois outils (échapper expéditeur, objet et extrait dans les balises `<mail>`)
- [ ] `app/agent/hooks.py` : vérification du brouillon et journal
- [ ] `passage_id`, remise à zéro de `ids_lus`, date du dernier passage, verrou contre deux passages simultanés
- [ ] Page journal dans le dashboard
- [ ] Test avec un mail piège
