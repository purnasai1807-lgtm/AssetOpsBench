# Architecture

```text
Telemetry producers
   | (HTTPS JSON; API key required)
   v
API ingress -> schema validation -> scenario store
   |                                  |
   v                                  v
Offline DSP feature extraction (not real-time)
   |
Context + identity checks        Evidence provenance
   |                                  |
   +------------> Evaluation engine <-+
                       |
               Safety policy checks
                       |
          Supported / abstain / review /
                    prohibited
                       |
              immutable result record
```

The service is deliberately outside the real-time protection loop. The stated
AcousticsAI transient path (<1.5 ms) and DSP frame timing are design constraints
supplied by the project owner, not measurements independently verified by this
repository.

## Initial implementation boundaries
- FastAPI JSON API and SQLModel persistence.
- Typed telemetry, context, evidence, finding, and result contracts.
- Deterministic evaluation rules.
- CLI for reproducible local evaluation.
- SQLite default for local use; PostgreSQL URL can be supplied through
  `AOB_DATABASE_URL` after configuring the appropriate SQLAlchemy driver.
- No Modbus client, CNC write path, automatic feed override, or E-stop path.


## DSP boundary
`assetopsbench.dsp.analyze_frame` is an offline feature extractor. It accepts finite normalized numeric samples and emits versioned, deterministic features. It does not decode raw packed 24-bit transport formats, run on the ESP32-S3, infer a fault, or make a control decision.
