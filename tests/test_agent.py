from cyber_triage_agent.graph import run_triage
from cyber_triage_agent.knowledge import retrieve_knowledge
from cyber_triage_agent.schemas import Incident


def test_retrieves_ransomware_playbook():
    incident = Incident(
        title="Shadow copies deleted and files encrypted",
        description="Host ran vssadmin delete shadows and created a ransom note.",
        observables=["vssadmin delete shadows", "ransom note"],
    )

    hits = retrieve_knowledge(incident)

    assert hits
    assert hits[0].category == "ransomware"


def test_triage_ransomware_demo_is_critical(monkeypatch):
    monkeypatch.delenv("QWEN_BASE_URL", raising=False)
    result = run_triage(
        {
            "id": "test-1",
            "title": "Mass file encryption",
            "description": "A workstation deleted shadow copies and renamed files to .locked.",
            "source": "EDR",
            "asset": "LAP-001",
            "observables": ["vssadmin", ".locked"],
            "user": "analyst.demo",
        }
    )

    assert result.severity == "critical"
    assert result.disposition == "confirmed_incident"
    assert "Declare a major incident" in result.escalation
    assert "Triage Report" in result.report
