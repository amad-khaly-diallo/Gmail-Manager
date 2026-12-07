import asyncio
from datetime import datetime, timedelta, timezone

from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, ResultMessage

from app.agent import etat
from app.agent.hooks import hooks
from app.agent.prompt import PROMPT
from app.agent.tools import gmail
from app.db.journal import debut_passage, dernier_passage_reussi, fin_passage

# Au tout premier passage, on remonte d'un jour
PREMIER_PASSAGE = timedelta(days=1)

options = ClaudeAgentOptions(
    system_prompt=PROMPT,
    mcp_servers={"gmail": gmail},
    # Isolation : aucun outil intégré, aucun autre serveur MCP, aucun réglage local
    tools=[],
    strict_mcp_config=True,
    setting_sources=[],
    permission_mode="dontAsk",
    allowed_tools=[
        "mcp__gmail__lire_mails",
        "mcp__gmail__ajouter_libelle",
        "mcp__gmail__creer_brouillon",
    ],
    hooks=hooks,
    max_turns=30,
)

_verrou = asyncio.Lock()


class PassageDejaEnCours(Exception):
    pass


async def _executer_agent(depuis: str) -> str:
    async with ClaudeSDKClient(options=options) as client:
        await client.query(f"Traite les mails non lus depuis {depuis}.")
        async for message in client.receive_response():
            if isinstance(message, ResultMessage):
                if message.is_error:
                    raise RuntimeError(f"L'agent s'est arrêté : {message.subtype}")
                return message.result or ""
    raise RuntimeError("L'agent n'a renvoyé aucun résultat")


async def lancer_passage() -> dict[str, str]:
    """Lance un passage complet. Lève PassageDejaEnCours si un autre tourne."""
    if _verrou.locked():
        raise PassageDejaEnCours
    async with _verrou:
        depuis = await dernier_passage_reussi() or (
            datetime.now(timezone.utc) - PREMIER_PASSAGE
        ).isoformat()
        passage_id = await debut_passage()
        etat.demarrer(passage_id, depuis)
        try:
            resume = await _executer_agent(depuis)
        except Exception as e:
            await fin_passage(passage_id, "echec", f"{type(e).__name__}: {e}")
            raise
        finally:
            etat.terminer()
        await fin_passage(passage_id, "reussi", resume)
        return {"passage_id": passage_id, "depuis": depuis, "resume": resume}
