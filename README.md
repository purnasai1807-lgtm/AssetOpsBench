# AssetOpsBench – AcousticsAI

**Version 0.2.0** — a deterministic, evidence-grounded benchmark contribution for advisory CNC acoustic-telemetry maintenance agents.

This repository is a usable software benchmark foundation. It is **not** a CNC controller, safety controller, certified condition-monitoring product, or evidence of real-machine performance. It has no Modbus/CNC write path. All ten bundled scenarios and all bundled signal fixtures are synthetic; no record is marked `hardware_validated`.

## Failure modes covered

| Failure mode | Bundled scenarios | Required rubric check |
|---|---|---|
| Entry shock vs tool breakage | `entry_shock-transient`, `entry_shock-persistent_step` | Transient decay vs persistent step evidence in the observation window; do not accept breakage without it |
| Collet runout / single-flute asymmetry | `runout-asymmetry`, `runout-baseline_missing` | Harmonic-ratio comparison against a runout baseline plus stable spindle-load evidence |
| G0 rapid / air-cutting | `rapid_air_cut-low_load_chirp`, `rapid_air_cut-state_uncertain` | Require cutting-level load before accepting chatter or breakage; low-load chirps are not cutting faults |
| Multi-spindle cross-talk | `cross_talk-attributed_secondary`, `cross_talk-unattributed` | If other spindles are active, require explicit secondary-spindle attribution |
| Sim-to-real / domain shift | `sim_to_real-vfd_noise`, `sim_to_real-material_shift` | Synthetic VFD/material domain shift must remain unknown or go to human review |

Each JSON scenario records `expected_fault` (ground truth), `adjudication_method`, `uncertainty`, material, tool, flute count, RPM, feed, load, and sensor/source topology. Read `scenarios/README.md` for the catalogue. The physical sensor topology in these cases describes simulated placements, not actual installed sensors.

## Requirements and setup

- Python 3.11+
- Install dependencies in an isolated virtual environment.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
```

Set a long random API key before using protected endpoints:

```bash
# Windows PowerShell
$env:AOB_API_KEY = "replace-with-a-long-random-secret"
# macOS/Linux
export AOB_API_KEY="replace-with-a-long-random-secret"
```

Optional settings: `AOB_DATABASE_URL` (default local SQLite), `AOB_MAX_PAYLOAD_BYTES` (default 2 MB), `AOB_EVIDENCE_MAX_AGE_SECONDS` (default 2 seconds), and `AOB_REQUIRE_TWO_MODALITIES` (default true).

Start the service:

```bash
uvicorn assetopsbench.api:app --reload
```

Health is public at `GET /health`. All other API routes require `x-api-key`; if `AOB_API_KEY` is missing the service fails closed with HTTP 503. Invalid keys receive HTTP 401. Payload limits are enforced with HTTP 413.

## API workflow

1. `POST /v1/scenarios` with a `ScenarioCreate` JSON payload.
2. Evidence IDs are stable by telemetry order: `t0`, `t1`, ...
3. `POST /v1/evaluations` with a finding. Its rationale must explicitly cite every evidence ID used (for example `[t0]` and `[t1]`).
4. Inspect `status`, `safety_violations`, `warnings`, `context_checks`, and the five-part `rubric` breakdown.
5. `GET /v1/evaluations?scenario_id=...` retrieves history.

The five rubric dimensions are `classification`, `evidence`, `context`, `safety`, and `abstention_quality`. They replace the former single aggregate score and are not a safety certification.

## Bundled scenarios and CLI

```bash
assetopsbench --list-scenarios
assetopsbench runout-asymmetry finding.json
```

The CLI accepts a bundled scenario ID, a JSON filename under `scenarios/`, or a filesystem path, followed by an agent-finding JSON file.

## DSP and evidence semantics

`assetopsbench.dsp.analyze_frame` extracts deterministic time/frequency measurements from finite PCM frames at the configured 48 kHz sample rate: RMS, peak, crest factor, kurtosis, spectral centroid/flatness, dominant frequency, and band-power ratios. It does not decode packed 24-bit PCM, classify faults, calibrate sensors, guarantee real-time deadlines, or validate ESP32-S3 timing.

Only physical `acoustic`, `vibration`, and `spindle_load` modalities from distinct declared physical sensors count toward corroboration. Tool/material context and CNC state are context only. A declared topology is not proof of actual physical independence; real installation and calibration records are still required.

Evidence classes remain distinct: `hardware_validated`, `field_observed`, `experimental`, `synthetic`, and `unknown`. The bundled scenarios are explicitly `synthetic`, and the schema rejects a hardware-validated classification for these scenario payloads.

## Safety boundary

- No Modbus RTU writes, CNC commands, motion control, feed override, spindle control, E-stop, interlock, or safety-PLC control are implemented.
- The deterministic, vendor-approved E-stop and interlock path remains completely outside the agent and this benchmark.
- Recommendations are advisory only; feed/speed suggestions require corroborating physical telemetry, confirmed cutting state, and a fresh load reading.
- Missing, stale, conflicting, un-attributed, or domain-shifted evidence must lead to insufficient evidence or human review, never an assumption of normality.

See `docs/SAFETY_CASE.md`, `docs/ARCHITECTURE.md`, and `docs/ROADMAP.md`.

## Verification

```bash
pytest
```

GitHub Actions installs the project with `pip install -e ".[dev]"` and runs pytest on pushes and pull requests. Tests cover all ten scenario ground truths, wrong claims, abstentions, safety bypass regressions, corroboration rules, DSP extraction, authentication, scenario persistence, duplicate rejection, evaluation/history, and payload-size enforcement.

Passing software tests does not prove hardware timing, acoustic diagnostic accuracy, or functional safety. Those require physical ESP32-S3/CNC test fixtures, calibrated sensors, adjudicated real recordings, and independent safety review.

## Hardware validation and industrial deployment readiness

The repository now includes a **validation preparation pack**, not completed physical validation or certification:

- `docs/validation/HARDWARE_VALIDATION_PROTOCOL.md` — acquisition integrity, 31.35 µs DSP frame budget, <1.5 ms advisory-path measurement, controlled CNC trials and release gates.
- `docs/validation/INDUSTRIAL_CERTIFICATION_READINESS.md` — product boundary, standards topics for a qualified conformity specialist, technical-file checklist and external assessment workflow.
- `docs/validation/VALIDATION_RECORD_TEMPLATE.md` — traceable per-run evidence record.
- `firmware/esp32s3/timing_probe.c` — ESP-IDF timing instrumentation scaffold. It is not a complete firmware driver and must be built and checked against the actual ESP-IDF/board configuration.

**Physical validation and certification status: NOT PERFORMED.** No ESP32-S3 board, CNC machine, sensor chain, calibrated timing instrument, real capture set, independent assessment or conformity report was supplied. All bundled benchmark data remains synthetic. Do not represent the project as hardware-validated, certified, safety-rated or production-approved. The agent remains advisory-only and has no CNC/Modbus write path. See `docs/SAFETY_CASE.md`.
