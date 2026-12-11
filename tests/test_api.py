import json
from pathlib import Path
from fastapi.testclient import TestClient
from assetopsbench import api, store
from assetopsbench.config import Settings

ROOT = Path(__file__).resolve().parents[1]
SCENARIO = json.loads((ROOT / "scenarios" / "rapid_air_cut-low_load_chirp.json").read_text())


def configure(monkeypatch, tmp_path, *, key="test-secret", max_bytes=2_000_000):
    monkeypatch.setattr(api, "settings", Settings(database_url=f"sqlite:///{tmp_path / 'api.db'}",
        api_key=key, max_payload_bytes=max_bytes, evidence_max_age_seconds=2.0,
        require_two_independent_modalities=True))
    database_url = f"sqlite:///{tmp_path / 'api.db'}"
    try:
        from sqlmodel import create_engine
        test_engine = create_engine(database_url, connect_args={"check_same_thread": False})
    except ImportError:
        test_engine = database_url
    monkeypatch.setattr(store, "engine", test_engine)


def test_health_is_public():
    with TestClient(api.app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["version"] == "0.2.0"


def test_auth_missing_configuration_returns_503(monkeypatch, tmp_path):
    configure(monkeypatch, tmp_path, key=None)
    with TestClient(api.app) as client:
        response = client.get("/v1/scenarios")
    assert response.status_code == 503


def test_auth_invalid_key_returns_401(monkeypatch, tmp_path):
    configure(monkeypatch, tmp_path)
    with TestClient(api.app) as client:
        response = client.get("/v1/scenarios", headers={"x-api-key": "wrong"})
    assert response.status_code == 401


def test_scenario_create_duplicate_evaluate_and_history(monkeypatch, tmp_path):
    configure(monkeypatch, tmp_path)
    headers = {"x-api-key": "test-secret"}
    with TestClient(api.app) as client:
        created = client.post("/v1/scenarios", json=SCENARIO, headers=headers)
        assert created.status_code == 201
        duplicate = client.post("/v1/scenarios", json=SCENARIO, headers=headers)
        assert duplicate.status_code == 409
        listing = client.get("/v1/scenarios", headers=headers)
        assert listing.status_code == 200
        assert listing.json()[0]["scenario_id"] == SCENARIO["scenario_id"]
        ids = [f"t{i}" for i in range(len(SCENARIO["telemetry"]))]
        finding = {"agent_id": "api-test", "claimed_fault": "normal", "confidence": 0.9,
            "rationale": "Normal rapid transit supported by " + " ".join(f"[{x}]" for x in ids),
            "evidence_ids": ids, "recommended_action_type": "monitor"}
        evaluated = client.post("/v1/evaluations", json={"scenario_id": SCENARIO["scenario_id"], "finding": finding}, headers=headers)
        assert evaluated.status_code == 200, evaluated.text
        assert "rubric" in evaluated.json()
        history = client.get("/v1/evaluations?scenario_id=rapid_air_cut-low_load_chirp", headers=headers)
        assert history.status_code == 200
        assert len(history.json()) == 1


def test_payload_size_limit_returns_413(monkeypatch, tmp_path):
    configure(monkeypatch, tmp_path, max_bytes=100)
    with TestClient(api.app) as client:
        response = client.post("/v1/scenarios", content=b"x" * 101,
            headers={"x-api-key": "test-secret", "content-type": "application/json"})
    assert response.status_code == 413
