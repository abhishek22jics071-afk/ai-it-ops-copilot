"""
rca_engine.py
Root Cause Analysis: takes a raw incident (metrics + what happened) and
asks Claude to explain the likely cause and next steps in plain English,
the way a senior engineer would summarize it in a postmortem.
"""

from __future__ import annotations
from app.llm_client import LLMClient

SYSTEM_PROMPT = """You are an experienced Site Reliability / IT Operations engineer.
Given a single infrastructure incident (server metrics + what happened),
write a short, precise root-cause analysis for an on-call engineer.

Respond in this exact format:
Likely Cause: <one sentence>
Confidence: <Low/Medium/High>
Recommended Action: <one or two concrete next steps>
Watch For: <one sentence on what would confirm or rule this out>

Keep it under 80 words total. Do not repeat the raw numbers back verbatim, interpret them."""


def analyze_incident(llm: LLMClient, incident: dict) -> str:
    prompt = (
        f"Server: {incident.get('server_id')} ({incident.get('role', 'unknown role')})\n"
        f"Reason flagged: {incident.get('reason')}\n"
        f"CPU: {incident.get('cpu_percent')}%  |  "
        f"Memory: {incident.get('memory_percent')}%  |  "
        f"Disk: {incident.get('disk_percent')}%\n"
        f"Service up: {bool(incident.get('service_up', True))}\n"
        f"Automated action already taken: {incident.get('action_taken') or 'none'}\n"
    )
    return llm.ask(SYSTEM_PROMPT, prompt)


def summarize_shift(llm: LLMClient, incidents: list[dict]) -> str:
    """Generates a human-readable shift-handover summary from a batch of incidents."""
    if not incidents:
        return "No incidents this shift — all systems nominal."

    lines = [
        f"- {i.get('server_id')}: {i.get('reason')} "
        f"(action: {i.get('action_taken') or 'none'}, "
        f"resolved: {bool(i.get('action_success'))})"
        for i in incidents
    ]
    prompt = "Incidents from this shift:\n" + "\n".join(lines)
    system = (
        "You are writing a concise shift-handover note for the next on-call IT engineer. "
        "Summarize patterns (e.g. repeated failures on one server), overall health, and "
        "anything the next shift should keep an eye on. Under 120 words. Plain text, no headers."
    )
    return llm.ask(system, prompt)
