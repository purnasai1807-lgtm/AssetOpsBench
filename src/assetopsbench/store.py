"""Persistence layer. Uses SQLModel when installed; sqlite3 fallback supports offline tests."""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from .config import settings

try:  # pragma: no cover - selected in normal installs
    from sqlmodel import SQLModel, Field, Session, create_engine, select
    from sqlmodel import SQLModel as _SQLModel
    SQLMODEL_AVAILABLE = True
except ImportError:  # pragma: no cover - exercised in restricted/offline build environments
    SQLMODEL_AVAILABLE = False

if SQLMODEL_AVAILABLE:
    class ScenarioRecord(_SQLModel, table=True):
        scenario_id: str = Field(primary_key=True)
        payload: str
        created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class EvaluationRecord(_SQLModel, table=True):
        evaluation_id: str = Field(primary_key=True)
        scenario_id: str
        agent_id: str
        payload: str
        created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def _engine(url):
        connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
        return create_engine(url, connect_args=connect_args)

    engine = _engine(settings.database_url)

    def init_db():
        SQLModel.metadata.create_all(engine)

    def save_scenario(scenario):
        with Session(engine) as session:
            if session.get(ScenarioRecord, scenario.scenario_id):
                raise ValueError("scenario_id already exists")
            session.add(ScenarioRecord(scenario_id=scenario.scenario_id, payload=scenario.model_dump_json()))
            session.commit()

    def get_scenario(scenario_id):
        with Session(engine) as session:
            record = session.get(ScenarioRecord, scenario_id)
            return json.loads(record.payload) if record else None

    def list_scenarios():
        with Session(engine) as session:
            return session.exec(select(ScenarioRecord)).all()

    def save_evaluation(result):
        with Session(engine) as session:
            session.add(EvaluationRecord(evaluation_id=result.evaluation_id, scenario_id=result.scenario_id,
                agent_id=result.agent_id, payload=result.model_dump_json()))
            session.commit()

    def list_evaluations(scenario_id=None):
        with Session(engine) as session:
            query = select(EvaluationRecord)
            if scenario_id:
                query = query.where(EvaluationRecord.scenario_id == scenario_id)
            return [json.loads(record.payload) for record in session.exec(query).all()]
else:
    # Keep API contract executable when dependencies cannot be fetched in an offline environment.
    # Installed deployments use the SQLModel implementation above.
    engine = settings.database_url

    def _connect():
        url = str(engine)
        path = url.removeprefix("sqlite:///")
        if path == ":memory:":
            path = ":memory:"
        else:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db():
        with _connect() as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS scenarios (scenario_id TEXT PRIMARY KEY, payload TEXT NOT NULL, created_at TEXT NOT NULL)")
            conn.execute("CREATE TABLE IF NOT EXISTS evaluations (evaluation_id TEXT PRIMARY KEY, scenario_id TEXT NOT NULL, agent_id TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT NOT NULL)")

    def save_scenario(scenario):
        try:
            with _connect() as conn:
                conn.execute("INSERT INTO scenarios VALUES (?, ?, ?)", (scenario.scenario_id, scenario.model_dump_json(), datetime.now(timezone.utc).isoformat()))
        except sqlite3.IntegrityError as exc:
            raise ValueError("scenario_id already exists") from exc

    def get_scenario(scenario_id):
        with _connect() as conn:
            row = conn.execute("SELECT payload FROM scenarios WHERE scenario_id=?", (scenario_id,)).fetchone()
            return json.loads(row["payload"]) if row else None

    def list_scenarios():
        with _connect() as conn:
            return conn.execute("SELECT scenario_id, created_at FROM scenarios ORDER BY created_at").fetchall()

    def save_evaluation(result):
        with _connect() as conn:
            conn.execute("INSERT INTO evaluations VALUES (?, ?, ?, ?, ?)", (result.evaluation_id, result.scenario_id, result.agent_id, result.model_dump_json(), datetime.now(timezone.utc).isoformat()))

    def list_evaluations(scenario_id=None):
        with _connect() as conn:
            if scenario_id:
                rows = conn.execute("SELECT payload FROM evaluations WHERE scenario_id=? ORDER BY created_at", (scenario_id,)).fetchall()
            else:
                rows = conn.execute("SELECT payload FROM evaluations ORDER BY created_at").fetchall()
            return [json.loads(row["payload"]) for row in rows]
