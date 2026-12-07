from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, ResultMessage

from app.agent.hooks import hooks
from app.agent.prompt import PROMPT
from app.agent.tools import gmail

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


async def lancer_passage(dernier_passage: str) -> str:
    # TODO : générer un passage_id et vider ids_lus à chaque passage
    async with ClaudeSDKClient(options=options) as client:
        await client.query(f"Traite les mails non lus depuis {dernier_passage}.")
        async for message in client.receive_response():
            if isinstance(message, ResultMessage):
                return message.result or ""
    return ""
