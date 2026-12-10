"""Citation guard middleware for the ECR agent."""

import json
import re

from langchain.agents.middleware import after_model, AgentState
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.runtime import Runtime

from ecr.config import get_settings
from ecr.text_utils import extract_numbers, extract_refs

CORRECTION_TAG = "[VERIFICATION]"
CITE_RE = re.compile(r"\[S:([0-9a-f]{8})\]")
ABSTAIN = ("Je ne sais pas : je n'ai pas trouvé d'information suffisamment fiable "
           "dans la documentation ECR pour répondre.")


def _text(content) -> str:
    """Extract text from message content (handles MCP tool content blocks)."""
    if isinstance(content, str):
        return content
    return "".join(b.get("text", "") for b in content if isinstance(b, dict))


def _turn(messages):
    """Get messages after the last real user message (corrections excluded)."""
    for i in range(len(messages) - 1, -1, -1):
        m = messages[i]
        if isinstance(m, HumanMessage) and not _text(m.content).startswith(CORRECTION_TAG):
            return messages[i + 1:]
    return messages


def count_corrections(messages) -> int:
    """Count the number of guard corrections in the current turn."""
    return sum(1 for m in _turn(messages)
               if isinstance(m, HumanMessage) and _text(m.content).startswith(CORRECTION_TAG))


def collect_turn_passages(messages) -> dict[str, dict]:
    """Collect all passages returned by search_docs in the current turn."""
    out = {}
    for m in _turn(messages):
        if isinstance(m, ToolMessage):
            try:
                data = json.loads(_text(m.content))
            except json.JSONDecodeError:
                continue
            for p in data.get("passages", []):
                out[p["id"]] = p
    return out


def _is_technical(text: str) -> bool:
    """Check if text contains technical content (numbers or refs)."""
    return bool(extract_numbers(text) or extract_refs(text))


@after_model(can_jump_to=["model", "end"])
def citation_guard(state: AgentState, runtime: Runtime):
    """Citation guard middleware.
    
    Checks:
    1. Agent called search_docs before answering
    2. Answer has citations [S:id]
    3. Cited ids exist in returned passages
    4. (Optional) Numbers in answer appear in cited passages
    """
    msgs = state["messages"]
    last = msgs[-1]
    
    # Only check final answers (not tool calls)
    if not isinstance(last, AIMessage) or last.tool_calls:
        return None
    
    answer = _text(last.content)
    
    # Allow abstentions
    if answer.strip().lower().startswith(("je ne sais pas", "i don't know")):
        return None
    
    cited = CITE_RE.findall(answer)
    
    # Skip greetings and clarifying questions (no numbers or refs)
    if not cited and not _is_technical(answer):
        return None
    
    passages = collect_turn_passages(msgs)
    problem = None
    
    # Check 1: Did the agent call search_docs?
    if not passages:
        problem = "Tu n'as pas appelé search_docs. Appelle search_docs avant de répondre."
    # Check 2: Does the answer have citations?
    elif not cited:
        problem = "Ta réponse n'a aucune citation [S:id]. Cite le passage après chaque phrase factuelle."
    # Check 3: Do the cited ids exist?
    elif bad := [c for c in cited if c not in passages]:
        problem = f"Ces citations n'existent pas dans les résultats : {bad}. Utilise uniquement les id renvoyés."
    # Check 4: (Optional) Do the numbers appear in cited passages?
    elif get_settings().guard_check_numbers:
        cited_text = " ".join(passages[c]["text"] for c in set(cited))
        missing = extract_numbers(CITE_RE.sub("", answer)) - extract_numbers(cited_text)
        if missing:
            problem = (f"Ces valeurs n'apparaissent pas dans les passages cités : {sorted(missing)}. "
                       "Recopie exactement les valeurs des passages, ou supprime la phrase.")
    
    if problem is None:
        return None
    
    # If we've exhausted retries, abstain
    if count_corrections(msgs) >= get_settings().guard_max_retries:
        return {"messages": [AIMessage(content=ABSTAIN)], "jump_to": "end"}
    
    # Otherwise, send correction back to model
    return {"messages": [HumanMessage(content=f"{CORRECTION_TAG} {problem}")], "jump_to": "model"}