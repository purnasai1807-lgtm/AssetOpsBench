# Hardware validation record template

Copy this file for each physical test campaign. Leave unknown fields blank and mark the run `NOT_TESTED`; never fill them with estimates.

- Campaign ID:
- Test ID:
- Date/time UTC:
- Operator / independent reviewer:
- Machine make/model/serial:
- CNC controller and firmware:
- ESP32-S3 board/module/revision:
- Firmware Git commit:
- Firmware binary SHA-256:
- ESP-IDF / compiler versions:
- Codec / ADC / microphone / vibration sensor part numbers:
- Sensor IDs, physical locations, spindle IDs and channel groups:
- Calibration certificate IDs and dates:
- Sample rate / word format / channel count:
- Tool / flute count / measured runout:
- Material / batch:
- RPM / feed / measured load / operating mode:
- Other spindles active:
- Ambient temperature / supply voltage:
- Oscilloscope / logic analyser model, serial and calibration:
- Raw capture URI and SHA-256:
- Test procedure revision:
- Expected result and acceptance threshold:
- Measured min / median / p95 / p99 / p99.9 / max:
- Missed samples / DMA overruns / deadline misses:
- Pass / fail / not tested:
- Deviations and corrective actions:
- Reviewer sign-off:

**Evidence class:** synthetic / replay / physical capture (select and justify). `hardware_validated` must remain false until the complete campaign is independently reviewed and approved.
