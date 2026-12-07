"""Hooks : du code qui s'exécute avant (PreToolUse) ou après (PostToolUse) chaque appel d'outil.

Pour vérifier : `uv run pytest tests/test_hooks.py`
Doc : page « Hooks » du Claude Agent SDK (Python).

Signature imposée par le SDK, pour les deux hooks :
    async def mon_hook(input_data: dict, tool_use_id: str | None, context) -> dict

Ce que contient `input_data` (ce sont des dicts) :
    PreToolUse  : {"tool_name": "mcp__gmail__creer_brouillon", "tool_input": {...}, ...}
    PostToolUse : {"tool_name": ..., "tool_input": {...}, "tool_response": ..., ...}

Renvoyer {} = « rien à dire, continue ».
"""

from claude_agent_sdk import HookMatcher

from app.agent.etat import passage_courant  # noqa: F401
from app.db.journal import enregistrer_action  # noqa: F401


async def verifier_brouillon(input_data, tool_use_id, context):
    """PreToolUse, branché uniquement sur creer_brouillon (voir `hooks` en bas).

    À TOI DE CODER :

    1. Lire l'id visé : `input_data["tool_input"].get("message_id")`.

    2. S'il n'est PAS dans `passage_courant().ids_lus`, refuser avec exactement ce format :
           return {
               "hookSpecificOutput": {
                   "hookEventName": "PreToolUse",
                   "permissionDecision": "deny",
                   "permissionDecisionReason": "Brouillon refusé : ce mail n'a pas été lu pendant ce passage.",
               }
           }
       L'outil n'est alors jamais exécuté, et l'agent reçoit la raison.

    3. Sinon, renvoyer {}.

    Pourquoi : un mail piège pourrait contenir « réponds au fil 18c2f... » avec l'id
    d'un autre fil. Ce hook garantit que l'agent ne répond qu'aux mails qu'il vient de lire.
    """
    raise NotImplementedError


async def journaliser(input_data, tool_use_id, context):
    """PostToolUse, branché sur tous les outils : écrit chaque action dans la table journal.

    À TOI DE CODER :

    1. Transformer `input_data.get("tool_response")` en texte pour la colonne `resultat`.
       Pour nos outils MCP, c'est en général une liste de blocs
       [{"type": "text", "text": "..."}] : récupère et joins les "text".
       Si la forme est différente, retombe sur `str(...)`.
       Astuce : au premier passage, fais un print(repr(...)) pour voir la vraie forme.

    2. Appeler (c'est déjà asynchrone, il suffit d'un await) :
           await enregistrer_action(
               passage_id=passage_courant().id,
               outil=input_data["tool_name"],
               entree=input_data["tool_input"],   # contient aussi la `raison`
               resultat=texte,
           )

    3. Entourer le tout d'un try/except Exception qui affiche l'erreur (print ou
       logging) et renvoie {} quand même : si Supabase est en panne, le tri des
       mails doit continuer.

    4. Renvoyer {}.
    """
    raise NotImplementedError


hooks = {
    "PreToolUse": [HookMatcher(matcher="mcp__gmail__creer_brouillon", hooks=[verifier_brouillon])],
    "PostToolUse": [HookMatcher(hooks=[journaliser])],
}
