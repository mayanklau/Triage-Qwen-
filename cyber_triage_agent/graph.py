from __future__ import annotations

from collections import Counter

from dotenv import load_dotenv
from langgraph.graph import END, StateGraph

from cyber_triage_agent.knowledge import retrieve_knowledge
from cyber_triage_agent.llm import load_analyst_model
from cyber_triage_agent.schemas import (
    Disposition,
    Incident,
    KnowledgeHit,
    Severity,
    TriageResult,
    TriageState,
)


SEVERITY_ORDER: dict[Severity, int] = {
    "low": 1,
    "medium": 2,
    "high": 3,
    "critical": 4,
}


def _max_severity(hits: list[KnowledgeHit]) -> Severity:
    if not hits:
        return "medium"
    return max(hits, key=lambda hit: SEVERITY_ORDER[hit.severity_hint]).severity_hint


def _dominant_category(hits: list[KnowledgeHit]) -> str:
    if not hits:
        return "unknown"
    counts = Counter(hit.category for hit in hits)
    return counts.most_common(1)[0][0]


def _retrieve(state: TriageState) -> TriageState:
    return {"knowledge": retrieve_knowledge(state["incident"])}


def _classify(state: TriageState) -> TriageState:
    incident = state["incident"]
    knowledge = state.get("knowledge", [])
    text = f"{incident.title} {incident.description} {' '.join(incident.observables)}".lower()
    severity = _max_severity(knowledge)
    category = _dominant_category(knowledge)

    if any(marker in text for marker in ["ransom", "encrypt", "shadow copy", ".locked"]):
        severity = "critical"
        disposition: Disposition = "confirmed_incident"
    elif any(marker in text for marker in ["approved mfa", "entered a password", "wire", "changed an iam policy"]):
        severity = "high" if severity != "critical" else severity
        disposition = "confirmed_incident"
    elif knowledge:
        disposition = "suspicious"
    else:
        disposition = "needs_human_review"

    confidence = min(0.95, 0.45 + (0.12 * len(knowledge)) + (0.03 * sum(hit.score for hit in knowledge)))
    rationale = [
        f"Matched {len(knowledge)} cyber triage playbook entries.",
        f"Dominant category is {category}.",
        f"Highest playbook severity hint is {severity}.",
    ]
    return {
        "category": category,
        "severity": severity,
        "disposition": disposition,
        "confidence": round(confidence, 2),
        "rationale": rationale,
    }


def _recommend(state: TriageState) -> TriageState:
    knowledge = state.get("knowledge", [])
    severity = state["severity"]
    seen: set[str] = set()
    actions: list[str] = []

    for hit in knowledge:
        for action in hit.guidance:
            if action not in seen:
                seen.add(action)
                actions.append(action)
            if len(actions) >= 6:
                break
        if len(actions) >= 6:
            break

    if not actions:
        actions = [
            "Preserve the alert, raw logs, and analyst notes.",
            "Validate the activity with the asset or application owner.",
            "Escalate if privileged access, sensitive data, or lateral movement is observed.",
        ]

    escalation = {
        "low": "Queue for normal SOC review and tune only after owner validation.",
        "medium": "Escalate to tier-2 if user impact or credential exposure is confirmed.",
        "high": "Escalate to incident response lead and begin containment/scoping immediately.",
        "critical": "Declare a major incident candidate and notify incident commander immediately.",
    }[severity]
    return {"immediate_actions": actions, "escalation": escalation}


def _draft_report(state: TriageState) -> TriageState:
    analyst = load_analyst_model()
    incident = state["incident"]
    knowledge = state.get("knowledge", [])
    model_reasoning = analyst.summarize(incident, knowledge)
    report = "\n".join(
        [
            f"# Triage Report: {incident.title}",
            "",
            f"- Incident ID: {incident.id}",
            f"- Source: {incident.source}",
            f"- Asset: {incident.asset or 'unknown'}",
            f"- User: {incident.user or 'unknown'}",
            f"- Category: {state['category']}",
            f"- Disposition: {state['disposition']}",
            f"- Severity: {state['severity']}",
            f"- Confidence: {state['confidence']}",
            "",
            "## Analyst Reasoning",
            model_reasoning,
            "",
            "## Immediate Actions",
            *[f"{index}. {action}" for index, action in enumerate(state["immediate_actions"], start=1)],
            "",
            "## Escalation",
            state["escalation"],
            "",
            "## Relevant Cyber Data",
            *[
                f"- {hit.title} [{hit.category}, {hit.severity_hint}, score={hit.score:.1f}]"
                for hit in knowledge
            ],
        ]
    )
    return {"report": report}


def _finalize(state: TriageState) -> TriageState:
    incident = state["incident"]
    return {
        "result": TriageResult(
            incident_id=incident.id,
            title=incident.title,
            disposition=state["disposition"],
            category=state["category"],
            severity=state["severity"],
            confidence=state["confidence"],
            rationale=state["rationale"],
            immediate_actions=state["immediate_actions"],
            escalation=state["escalation"],
            relevant_knowledge=state.get("knowledge", []),
            report=state["report"],
        )
    }


def build_graph():
    load_dotenv()
    graph = StateGraph(TriageState)
    graph.add_node("retrieve_cyber_knowledge", _retrieve)
    graph.add_node("classify_and_score", _classify)
    graph.add_node("recommend_actions", _recommend)
    graph.add_node("draft_report_with_qwen", _draft_report)
    graph.add_node("finalize", _finalize)

    graph.set_entry_point("retrieve_cyber_knowledge")
    graph.add_edge("retrieve_cyber_knowledge", "classify_and_score")
    graph.add_edge("classify_and_score", "recommend_actions")
    graph.add_edge("recommend_actions", "draft_report_with_qwen")
    graph.add_edge("draft_report_with_qwen", "finalize")
    graph.add_edge("finalize", END)
    return graph.compile()


def run_triage(incident: Incident | dict) -> TriageResult:
    parsed = incident if isinstance(incident, Incident) else Incident.model_validate(incident)
    result = build_graph().invoke({"incident": parsed})
    return result["result"]
