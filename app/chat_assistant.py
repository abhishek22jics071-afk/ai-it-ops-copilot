"""
chat_assistant.py
Lets a human ask plain-English questions about infrastructure history,
e.g. "what happened to web-server-01 last night?" or "which server fails
the most?" — it retrieves relevant incidents and asks Claude to answer
using only that retrieved context (basic retrieval-augmented generation).
"""

from __future__ import annotations
from app.llm_client import LLMClient

SYSTEM_PROMPT = """You are an IT operations assistant. Answer the user's question
using ONLY the incident data provided below — do not invent servers, numbers,
or events that aren't in the data. If the data doesn't contain the answer,
say so plainly. Be concise and direct, like a helpful colleague, not a report."""


def _format_incidents(incidents: list[dict]) -> str:
    if not incidents:
        return "(no incident data available)"
    lines = []
    for i in incidents:
        lines.append(
            f"- server={i.get('server_id')} role={i.get('role')} "
            f"reason='{i.get('reason')}' cpu={i.get('cpu_percent')}% "
            f"mem={i.get('memory_percent')}% disk={i.get('disk_percent')}% "
            f"action={i.get('action_taken')} resolved={bool(i.get('action_success'))} "
            f"time={i.get('time_str', i.get('timestamp'))}"
        )
    return "\n".join(lines)


def ask_about_infrastructure(llm: LLMClient, question: str, incidents: list[dict]) -> str:
    context = _format_incidents(incidents)
    prompt = f"Incident data:\n{context}\n\nQuestion: {question}"
    return llm.ask(SYSTEM_PROMPT, prompt)
