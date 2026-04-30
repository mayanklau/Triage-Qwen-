from __future__ import annotations

import json
import re
from pathlib import Path

from cyber_triage_agent.schemas import Incident, KnowledgeHit


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
KNOWLEDGE_PATH = DATA_DIR / "cyber_knowledge.jsonl"


def _tokens(text: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9_.:-]+", text.lower()) if len(token) > 2}


def load_knowledge(path: Path = KNOWLEDGE_PATH) -> list[dict]:
    with path.open("r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def retrieve_knowledge(incident: Incident, limit: int = 3) -> list[KnowledgeHit]:
    haystack = " ".join(
        [
            incident.title,
            incident.description,
            incident.source,
            incident.asset or "",
            incident.user or "",
            " ".join(incident.observables),
        ]
    )
    incident_terms = _tokens(haystack)
    scored: list[KnowledgeHit] = []

    for item in load_knowledge():
        keyword_terms = set(item["keywords"])
        title_terms = _tokens(item["title"])
        category_terms = _tokens(item["category"])
        overlap = incident_terms & (keyword_terms | title_terms | category_terms)
        phrase_hits = sum(1 for keyword in item["keywords"] if keyword.lower() in haystack.lower())
        score = (len(overlap) * 2.0) + (phrase_hits * 1.5)
        if score <= 0:
            continue
        scored.append(
            KnowledgeHit(
                id=item["id"],
                title=item["title"],
                category=item["category"],
                severity_hint=item["severity_hint"],
                score=score,
                guidance=item["guidance"],
            )
        )

    scored.sort(key=lambda hit: hit.score, reverse=True)
    return scored[:limit]
