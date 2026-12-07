# Gmail-Manager

Agent qui trie les mails Gmail et prépare des brouillons. Il n'envoie jamais rien.
Détails : [cahier-de-charge.md](cahier-de-charge.md).

## Structure

```
backend/
  app/main.py       POST /agent (protégé par secret), GET /health
  app/agent/        prompt, outils MCP, hooks, état et lancement d'un passage
  app/gmail/        appels à l'API Gmail
  app/db/           Supabase : passages et journal
  connexion.py      autorisation OAuth, crée token.json
  lancer.py         lance un passage à la main
  essai_gmail.py    essaie les fonctions Gmail sur la vraie boîte
  tests/
  pyproject.toml    dépendances (uv), uv.lock les fige
dashboard/          Next.js
supabase/migrations tables passages et journal
```

## Installation

1. **Google Cloud** : activer l'API Gmail, créer un identifiant OAuth « Application de bureau »,
   enregistrer le fichier sous `backend/credentials.json`.
2. **Supabase** : exécuter le SQL de `supabase/migrations/`.
3. **Backend** (avec [uv](https://docs.astral.sh/uv/)) :
   ```bash
   cd backend
   uv sync                   # crée .venv et installe tout (uv.lock)
   cp .env.example .env      # puis remplir
   uv run connexion.py
   uv run uvicorn app.main:app --reload
   uv run pytest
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

## Avancement

Voir [PLAN.md](PLAN.md).
