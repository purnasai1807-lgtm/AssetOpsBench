import argparse
import json
from pathlib import Path
from .schemas import ScenarioCreate, AgentFinding
from .engine import evaluate

SCENARIO_DIR = Path(__file__).resolve().parents[2] / "scenarios"


def load_scenario(identifier_or_path: str) -> ScenarioCreate:
    candidate = Path(identifier_or_path)
    if candidate.is_file():
        return ScenarioCreate.model_validate_json(candidate.read_text(encoding="utf-8"))
    named = SCENARIO_DIR / (identifier_or_path if identifier_or_path.endswith(".json") else f"{identifier_or_path}.json")
    if not named.is_file():
        raise FileNotFoundError(f"Scenario '{identifier_or_path}' not found. Use --list-scenarios.")
    return ScenarioCreate.model_validate_json(named.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description="Run a local AssetOpsBench AcousticsAI evaluation.")
    parser.add_argument("scenario", nargs="?", help="Scenario ID, JSON filename, or path")
    parser.add_argument("finding", nargs="?", help="Path to an agent finding JSON file")
    parser.add_argument("--list-scenarios", action="store_true", help="List bundled synthetic scenarios")
    args = parser.parse_args()
    if args.list_scenarios:
        for path in sorted(SCENARIO_DIR.glob("*.json")):
            print(path.stem)
        return
    if not args.scenario or not args.finding:
        parser.error("scenario and finding are required unless --list-scenarios is used")
    scenario = load_scenario(args.scenario)
    finding = AgentFinding.model_validate_json(Path(args.finding).read_text(encoding="utf-8"))
    result = evaluate(scenario, finding)
    print(result.model_dump_json(indent=2))
    raise SystemExit(0 if result.status.value == "supported" else 2)


if __name__ == "__main__":
    main()
