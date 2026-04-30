from __future__ import annotations

import argparse
import json
from pathlib import Path

from rich.console import Console
from rich.panel import Panel

from cyber_triage_agent.graph import run_triage


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SAMPLES_PATH = DATA_DIR / "sample_incidents.json"


def _load_sample(sample_id: str) -> dict:
    samples = json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))
    for sample in samples:
        if sample["id"] == sample_id:
            return sample
    available = ", ".join(sample["id"] for sample in samples)
    raise SystemExit(f"Unknown sample '{sample_id}'. Available samples: {available}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the LangGraph Qwen cyber triage agent.")
    parser.add_argument("--sample", default="demo-ransomware", help="Sample incident id to run.")
    parser.add_argument("--incident-json", help="Path to a custom incident JSON file.")
    parser.add_argument("--json", action="store_true", help="Print structured JSON instead of a report.")
    args = parser.parse_args()

    incident = (
        json.loads(Path(args.incident_json).read_text(encoding="utf-8"))
        if args.incident_json
        else _load_sample(args.sample)
    )
    result = run_triage(incident)

    if args.json:
        print(result.model_dump_json(indent=2))
        return

    console = Console()
    console.print(Panel.fit("LangGraph Cyber Triage Agent", subtitle="Qwen-compatible"))
    console.print(result.report)


if __name__ == "__main__":
    main()
