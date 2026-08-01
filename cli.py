"""
cli.py
AI IT Ops Copilot — command-line entry point.

Usage:
    python cli.py rca                  # AI root-cause analysis on each incident
    python cli.py summary              # AI-generated shift-handover summary
    python cli.py chat                 # interactive Q&A over incident history
    python cli.py anomalies            # run the statistical anomaly detector on sample metric streams

Options:
    --db path/to/incidents.db          # use real data from the monitoring project
                                          instead of the bundled sample data
"""

import argparse
import os
import random

from app.llm_client import LLMClient
from app.incident_loader import load_incidents
from app.rca_engine import analyze_incident, summarize_shift
from app.chat_assistant import ask_about_infrastructure
from app.anomaly_detector import RollingZScoreDetector

SAMPLE_JSON = os.path.join(os.path.dirname(__file__), "demo_data", "sample_incidents.json")


def cmd_rca(incidents, llm):
    print(f"Running AI root-cause analysis on {len(incidents)} incident(s)...\n")
    for inc in incidents:
        print(f"── {inc.get('server_id')} — {inc.get('reason')} ──")
        print(analyze_incident(llm, inc))
        print()


def cmd_summary(incidents, llm):
    print("Generating AI shift-handover summary...\n")
    print(summarize_shift(llm, incidents))


def cmd_chat(incidents, llm):
    print("AI IT Ops Copilot — ask about your infrastructure. Type 'exit' to quit.\n")
    print("Example: \"which server has failed the most?\" or \"what happened to web-server-01?\"\n")
    while True:
        try:
            question = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not question or question.lower() in ("exit", "quit"):
            break
        answer = ask_about_infrastructure(llm, question, incidents)
        print(f"copilot> {answer}\n")


def cmd_anomalies():
    """Demonstrates the offline statistical anomaly detector with a synthetic metric stream."""
    print("Feeding a synthetic CPU metric stream through the rolling z-score detector...\n")
    detector = RollingZScoreDetector(window_size=15, threshold=2.5, min_samples=6)
    random.seed(7)
    values = [random.uniform(20, 40) for _ in range(15)] + [92.0, 30.0, 88.5, 25.0]
    for i, v in enumerate(values):
        anomaly = detector.observe("web-server-01", "cpu_percent", v)
        flag = ""
        if anomaly:
            flag = f"  <-- ANOMALY (z={anomaly.z_score}, baseline mean={anomaly.baseline_mean}%)"
        print(f"reading {i+1:>2}: {v:5.1f}%{flag}")


def main():
    parser = argparse.ArgumentParser(description="AI IT Ops Copilot")
    parser.add_argument("command", choices=["rca", "summary", "chat", "anomalies"])
    parser.add_argument("--db", default=None, help="Path to monitoring project's incidents.db (optional)")
    args = parser.parse_args()

    if args.command == "anomalies":
        cmd_anomalies()
        return

    incidents = load_incidents(args.db, SAMPLE_JSON)
    llm = LLMClient()
    if not llm.live:
        print("(No ANTHROPIC_API_KEY set — running in offline/demo mode. "
              "See README to enable live AI responses.)\n")

    if args.command == "rca":
        cmd_rca(incidents, llm)
    elif args.command == "summary":
        cmd_summary(incidents, llm)
    elif args.command == "chat":
        cmd_chat(incidents, llm)


if __name__ == "__main__":
    main()
