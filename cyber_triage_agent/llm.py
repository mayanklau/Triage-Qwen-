from __future__ import annotations

import os
from typing import Protocol

from langchain_openai import ChatOpenAI

from cyber_triage_agent.schemas import Incident, KnowledgeHit


class AnalystModel(Protocol):
    def summarize(self, incident: Incident, knowledge: list[KnowledgeHit]) -> str:
        """Return analyst reasoning in plain English."""


class QwenChatAnalyst:
    """OpenAI-compatible client for Qwen-family instruct models."""

    def __init__(self) -> None:
        base_url = os.getenv("QWEN_BASE_URL")
        model = os.getenv("QWEN_MODEL", "Qwen/Qwen2.5-27B-Instruct")
        api_key = os.getenv("QWEN_API_KEY") or "local-key"
        if not base_url:
            raise ValueError("QWEN_BASE_URL is not configured")
        self.client = ChatOpenAI(
            base_url=base_url,
            api_key=api_key,
            model=model,
            temperature=0.1,
        )

    def summarize(self, incident: Incident, knowledge: list[KnowledgeHit]) -> str:
        playbook = "\n".join(
            f"- {hit.title} ({hit.category}, {hit.severity_hint}): "
            + "; ".join(hit.guidance[:3])
            for hit in knowledge
        )
        prompt = (
            "You are a cyber SOC tier-2 triage analyst. Use only defensive, "
            "incident-response guidance. Produce concise reasoning for severity, "
            "disposition, and immediate containment.\n\n"
            f"Incident title: {incident.title}\n"
            f"Description: {incident.description}\n"
            f"Source: {incident.source}\n"
            f"Asset: {incident.asset}\n"
            f"User: {incident.user}\n"
            f"Observables: {', '.join(incident.observables)}\n\n"
            f"Relevant cyber training/playbook data:\n{playbook}\n"
        )
        return self.client.invoke(prompt).content


class RuleBasedCyberAnalyst:
    """Deterministic fallback so the demo works without a running Qwen server."""

    def summarize(self, incident: Incident, knowledge: list[KnowledgeHit]) -> str:
        if not knowledge:
            return "No strong playbook match. Human review is recommended before closure."
        top = knowledge[0]
        return (
            f"Top match is {top.title}, indicating {top.category} activity. "
            f"The incident includes observables that map to a {top.severity_hint} "
            "playbook, so prioritize containment, evidence preservation, and scoping."
        )


def load_analyst_model() -> AnalystModel:
    if os.getenv("QWEN_BASE_URL"):
        return QwenChatAnalyst()
    return RuleBasedCyberAnalyst()
