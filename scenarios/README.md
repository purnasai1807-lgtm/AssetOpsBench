# Bundled synthetic CNC scenarios

All ten scenarios are explicitly `evidence_class="synthetic"`; none are field-observed or hardware-validated. Ground truth is documented in each JSON file using `expected_fault`, `adjudication_method`, `uncertainty`, and `failure_mode:*` tags. The synthetic physical-sensor topology describes simulated sensor placements, not actual installations.

| Failure mode | Scenario IDs | Rubric check |
|---|---|---|
| Entry shock vs breakage | entry_shock-transient; entry_shock-persistent_step | Decay time vs persistent step evidence |
| Runout / single-flute asymmetry | runout-asymmetry; runout-baseline_missing | Harmonic-ratio deviation from baseline plus stable load |
| G0 rapid / air-cutting | rapid_air_cut-low_load_chirp; rapid_air_cut-state_uncertain | Cutting-load threshold and abstention |
| Multi-spindle cross-talk | cross_talk-attributed_secondary; cross_talk-unattributed | Explicit secondary spindle attribution |
| Sim-to-real | sim_to_real-vfd_noise; sim_to_real-material_shift | Unknown / human review for domain shift |
