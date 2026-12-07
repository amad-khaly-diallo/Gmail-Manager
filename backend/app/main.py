import secrets

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException

from app.agent.runner import PassageDejaEnCours, lancer_passage
from app.config import BACKEND_DIR, get_settings

# Le SDK lit ANTHROPIC_API_KEY dans l'environnement
load_dotenv(BACKEND_DIR / ".env")

app = FastAPI(title="Agent mail")


def verifier_secret(x_agent_secret: str = Header(default="")) -> None:
    attendu = get_settings().agent_secret
    # Secret non configuré = tout est refusé
    if not attendu or not secrets.compare_digest(x_agent_secret.encode(), attendu.encode()):
        raise HTTPException(status_code=401, detail="Secret invalide")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/agent", dependencies=[Depends(verifier_secret)])
async def agent() -> dict[str, str]:
    try:
        return await lancer_passage()
    except PassageDejaEnCours:
        raise HTTPException(status_code=409, detail="Un passage est déjà en cours")
