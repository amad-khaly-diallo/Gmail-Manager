"""Lance un passage à la main, sans n8n ni serveur : `uv run lancer.py`."""

import asyncio

from dotenv import load_dotenv

from app.config import BACKEND_DIR

load_dotenv(BACKEND_DIR / ".env")

from app.agent.runner import lancer_passage  # noqa: E402

if __name__ == "__main__":
    resultat = asyncio.run(lancer_passage())
    print(f"Passage {resultat['passage_id']} (depuis {resultat['depuis']})\n")
    print(resultat["resume"])
