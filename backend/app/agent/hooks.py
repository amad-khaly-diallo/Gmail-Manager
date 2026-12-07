from claude_agent_sdk import HookMatcher


async def verifier_brouillon(input_data, tool_use_id, context):
    # TODO : refuser si message_id n'est pas dans ids_lus
    raise NotImplementedError


async def journaliser(input_data, tool_use_id, context):
    # TODO : insérer l'action dans la table journal
    raise NotImplementedError


hooks = {
    "PreToolUse": [HookMatcher(matcher="mcp__gmail__creer_brouillon", hooks=[verifier_brouillon])],
    "PostToolUse": [HookMatcher(hooks=[journaliser])],
}
