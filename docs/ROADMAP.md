# Engineering roadmap

## Included in 0.2.0
- Ten documented synthetic scenarios covering five CNC acoustic failure/domain-shift modes.
- Physical sensor topology, DSP feature schema, spindle concurrency context, and advisory action enum.
- Physical-modality corroboration, rationale evidence citations, mode-specific rubrics, safe abstention, and advisory-only feed recommendation gating.
- Five-dimension rubric breakdown, API authentication and payload-size checks, CLI scenario loader, and CI test workflow.

## Required before real-world claims
1. Acquire and version raw 48 kHz / 24-bit recordings with documented sensor placement, calibration, CNC state, tool/material metadata, and ground-truth adjudication.
2. Implement and independently verify packed 24-bit PCM ingestion, synchronization, clock-drift handling, dropped-frame detection, and signal-quality checks.
3. Establish validated per-tool/material/spindle baselines for runout harmonics, single-flute asymmetry, and load stability.
4. Validate entry-shock decay and persistent-step criteria against actual breakage events; quantify false alarms and missed detections.
5. Implement source attribution for multi-spindle cross-talk with controlled isolation experiments.
6. Conduct sim-to-real evaluation across VFD switching states, materials, tools, spindle speeds, and unseen machines.
7. Add dataset/model versioning, immutable provenance, role-based access, database migrations, retention controls, observability, and load/recovery testing.
8. Execute hardware-in-the-loop, fault-injection, communications-loss, and independent safety reviews on a guarded test cell.

No roadmap item should be described as completed until its evidence package and acceptance criteria are recorded. The deterministic E-stop/interlock system must remain outside agent reasoning and outside this application.
