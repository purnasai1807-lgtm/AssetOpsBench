# Validation pack

This pack prepares the project for physical validation and external conformity assessment. It does not claim that either has occurred.

- `HARDWARE_VALIDATION_PROTOCOL.md`: acquisition, DSP timing, latency and CNC trial procedures.
- `INDUSTRIAL_CERTIFICATION_READINESS.md`: product boundary, standards topics, technical file and external assessment workflow.
- `VALIDATION_RECORD_TEMPLATE.md`: per-run traceability record.
- `../../firmware/esp32s3/timing_probe.c`: ESP-IDF GPIO/cycle-counter instrumentation scaffold; compile and verify against the exact board and ESP-IDF version before use.

All scenario data in the benchmark remains synthetic. Do not set any hardware-validation field until real measurements have been captured and independently reviewed.
