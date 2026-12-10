# Hardware validation protocol — ESP32-S3 / CNC acoustic telemetry

**Status:** protocol only; no hardware has been tested. All results must remain `not_tested` until measured on the identified physical setup. Never set `hardware_validated=true` from simulation, unit tests, or this document.

## 1. Purpose and boundary

Validate acquisition integrity, timestamping, DSP execution time, transient-path latency, telemetry association, and fault-detection evidence on a real ESP32-S3 installation. AssetOpsBench remains advisory-only. It must not write Modbus registers, command feed/speed, reset faults, or replace machine guarding, interlocks, emergency stops, or the CNC safety controller.

## 2. Required test equipment

- ESP32-S3 board with exact module/revision and production-intended firmware build.
- Production-intended acoustic front end / codec and microphone; record part numbers, gain, anti-alias filter and calibration.
- Vibration sensor and spindle-load source if used by the corroboration policy.
- CNC machine with documented machine identity, spindle identity, tool, material, RPM, feed and operating mode.
- Oscilloscope or logic analyser with calibrated timebase; two channels minimum for DSP-entry/DSP-exit markers, preferably a third for acquisition/interrupt marker.
- Calibrated signal generator or replay fixture for controlled electrical/acoustic injection. Replay is not a substitute for cutting trials.
- Temperature and supply-voltage measurement; stable power and safe guarded test area.
- Independent machine-safety verification by the machine integrator.

## 3. Test identity and traceability

For every run record: test ID; UTC start/end; operator; machine and spindle serial/ID; ESP32-S3 module/revision; firmware Git commit and binary SHA-256; compiler and ESP-IDF versions; sensor IDs/locations/channel groups; front-end gain/filter; sample rate/bit depth; calibration certificate IDs; tool geometry/flute count; tool wear state; material and batch; RPM/feed/load; CNC mode; other-spindle state; ambient temperature; supply voltage; instrument model/serial/calibration; raw capture URI and SHA-256; expected result; measured result; reviewer and disposition.

All generated/replayed data must be tagged `evidence_class="synthetic"` or `replay`; real machine captures must be tagged according to the project's approved evidence taxonomy and must never be silently relabelled synthetic or hardware-validated. Preserve raw immutable captures and processing versions.

## 4. Acquisition integrity tests

1. Confirm the codec/ADC actually provides the configured 48,000 samples/s and 24-bit sample words. Document whether the transport is packed 24-bit or 32-bit container format; verify sign extension and byte order with known positive/negative calibration values.
2. Capture at least 10 minutes of a stable calibration tone and a zero-input/noise-floor interval. Check missing/duplicated samples, clipping, channel swaps, DC offset, timestamp monotonicity and buffer overruns.
3. Verify anti-alias response and front-end gain against calibrated input levels.
4. Verify clock drift against an external reference over the full acquisition interval. Report ppm and accumulated time error; do not infer this from software timestamps alone.
5. Repeat across expected supply and temperature range. Record brownouts, resets, DMA overruns and recovery behaviour.

**Pass criteria:** exact sample count within the declared clock tolerance; no unexplained sample gaps/duplicates; no clipping at specified operating levels; known calibration values decoded within the front-end's documented tolerance; monotonic timestamps; zero unhandled DMA overruns. Define numerical tolerances from the selected codec, clock source and sensor calibration before testing—do not invent them after observing results.

## 5. DSP execution-time and transient-path timing

The project targets a DSP frame execution time of approximately 31.35 microseconds and a transient protection/advisory-path processing target below 1.5 milliseconds. These are requirements to measure, not verified facts. Clarify whether the 1.5 ms interval ends at a software decision, a GPIO output, or a machine-side observation; because this project is advisory-only, it must not be described as a safety response time.

1. Instrument the start and end of the exact production DSP function with a dedicated GPIO marker. Toggle a separate marker at the earliest relevant sample/interrupt boundary if acquisition-to-result latency is being measured.
2. Capture markers on a calibrated oscilloscope/logic analyser. Use the instrument's timebase, not only CPU cycle counters, as the acceptance measurement.
3. Measure at least 1,000,000 frames under worst intended load, including Wi-Fi/Bluetooth state as applicable, logging, concurrent tasks, maximum channel count, buffer boundary conditions and cache/flash activity.
4. Report minimum, median, p95, p99, p99.9, maximum, missed deadlines and histogram. Include warm-up and cold-start results separately.
5. Measure end-to-end acquisition-to-advisory-output latency with a repeatable injected transient and a physical marker at the output boundary. Do not connect this marker to an E-stop, interlock or CNC command.
6. Repeat after compiler optimisation, ESP-IDF, clock, firmware or DSP changes.

**Pass criteria:** the maximum observed DSP execution time is at or below 31.35 microseconds if that is a hard frame budget; zero missed frame deadlines in the declared stress run; the defined acquisition-to-advisory endpoint is below 1.5 milliseconds if that remains a product requirement. If the maximum exceeds either threshold, fail the test and revise/optimise/retest. State sample count and confidence limitations; a finite test does not prove a mathematical worst-case execution time.

## 6. Controlled CNC trial matrix

Conduct only under the machine manufacturer's procedures and a qualified operator. Start with non-cutting controlled tests, then guarded low-risk cuts, then approved production-envelope trials. Never deliberately create a hazardous tool failure on an occupied or unguarded machine.

| Trial family | Controlled conditions | Required ground-truth evidence |
|---|---|---|
| Entry shock vs breakage | Plunge/entry transients and safe surrogate/replay; separate approved tool-damage capture | CNC event log, tool inspection, acoustic waveform and spindle-load trend |
| Runout / flute asymmetry | Measured runout at tool tip; known tool geometry and stable load | Dial/laser runout measurement, tool inspection, spindle-load and harmonic baseline |
| G0 / air-cut chirps | Known rapid/air-cut states and known cutting states | CNC mode/state trace plus independent load measurement |
| Multi-spindle cross-talk | One spindle active, then controlled combinations of spindles | Per-spindle tach/reference and synchronized channel topology |
| Sim-to-real | Different materials, tools, VFD switching states and operating conditions | Material/tool records, VFD state, calibrated captures, independent expert labels |

For each fault class collect normal, fault, ambiguous and out-of-distribution examples across multiple days and setups. Split train/tune/test by physical machine or session, not random adjacent windows, to prevent leakage.

## 7. Evaluation metrics and release gates

Report per-class precision, recall, F1, confusion matrix, false alarms per spindle-hour, missed-event rate, abstention rate, calibration/reliability, detection delay, coverage by machine/material/tool, and performance on held-out machines/sessions. Report confidence intervals and sample counts. Separate `unknown`, `needs_human_review`, and known fault classes. No missing measurement may be interpreted as normal.

Release gates:
- Every test record has complete traceability metadata and immutable raw capture hash.
- Independent reviewers adjudicate labels without seeing model output where practicable.
- No safety bypass, interlock bypass, E-stop command or machine-write capability exists in the shipped agent path.
- Feed/speed suggestions remain advisory and require the configured independent physical corroboration, cutting state and fresh load evidence.
- All critical failure modes have held-out evidence and pre-registered acceptance thresholds.
- A competent machine integrator approves installation, wiring, mounting, EMC, environmental and operational risk controls.

## 8. Required report

Publish a signed report with test setup photographs, wiring and sensor map, instrument calibration, firmware hashes, raw-data hashes, test scripts, all distributions, failed runs, deviations, corrective actions, independent reviewer sign-off and explicit scope exclusions. A successful bench test is not a product safety certification.
