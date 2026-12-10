import hmac
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from .config import settings
from .schemas import ScenarioCreate, EvaluationRequest, EvaluationResult
from .store import init_db, save_scenario, get_scenario, list_scenarios, save_evaluation, list_evaluations
from .engine import evaluate

@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="AssetOpsBench – AcousticsAI",
    version="0.2.0",
    description="Evidence-grounded industrial maintenance-agent evaluation. Advisory only; never a machine safety controller.",
    lifespan=lifespan,
)


@app.middleware("http")
async def request_guard(request: Request, call_next):
    protected = request.url.path not in {"/health", "/docs", "/openapi.json", "/redoc"}
    if protected:
        if not settings.api_key:
            return JSONResponse(status_code=503, content={"detail": "API authentication is not configured; set AOB_API_KEY."})
        supplied = request.headers.get("x-api-key", "")
        if not hmac.compare_digest(supplied, settings.api_key):
            return JSONResponse(status_code=401, content={"detail": "Invalid API key"})
    content_length = request.headers.get("content-length")
    if content_length:
        try:
            if int(content_length) > settings.max_payload_bytes:
                return JSONResponse(status_code=413, content={"detail": "Payload too large"})
        except ValueError:
            return JSONResponse(status_code=400, content={"detail": "Invalid Content-Length"})
    body = await request.body()
    if len(body) > settings.max_payload_bytes:
        return JSONResponse(status_code=413, content={"detail": "Payload too large"})
    return await call_next(request)


@app.get("/health")
def health():
    return {"status": "ok", "service": "assetopsbench-acousticsai", "mode": "advisory-evaluation-only", "version": "0.2.0"}


@app.post("/v1/scenarios", status_code=201)
def create_scenario(scenario: ScenarioCreate):
    try:
        save_scenario(scenario)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return {"scenario_id": scenario.scenario_id, "stored": True}


@app.get("/v1/scenarios")
def get_scenarios():
    items = list_scenarios()
    return [{"scenario_id": x["scenario_id"] if hasattr(x, "keys") else x.scenario_id,
             "created_at": x["created_at"] if hasattr(x, "keys") else x.created_at} for x in items]


@app.get("/v1/scenarios/{scenario_id}")
def scenario_detail(scenario_id: str):
    item = get_scenario(scenario_id)
    if not item:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return item


@app.post("/v1/evaluations", response_model=EvaluationResult)
def create_evaluation(request: EvaluationRequest):
    raw = get_scenario(request.scenario_id)
    if not raw:
        raise HTTPException(status_code=404, detail="Scenario not found")
    scenario = ScenarioCreate.model_validate(raw)
    result = evaluate(scenario, request.finding)
    save_evaluation(result)
    return result


@app.get("/v1/evaluations")
def evaluation_history(scenario_id: str | None = None):
    return list_evaluations(scenario_id)
