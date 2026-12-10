# Safety case and operating boundary

## Intended use
AssetOpsBench evaluates maintenance-agent outputs. It is not a CNC controller,
functional-safety system, safety PLC, emergency-stop implementation, or certified
condition-monitoring product.

## Non-negotiable boundary
- No API in this service writes Modbus registers or commands CNC motion.
- No agent can operate E-stop, interlocks, servo enable, spindle enable, or safety PLC.
- The deterministic, vendor-approved E-stop and interlock path remains independent of this application and outside all agent reasoning; this service cannot modify, delay, suppress, or replace it.
- Recommendations are advisory and require independent machine-vendor-approved
  validation and authorized human/control-system workflows.
- The benchmark must never be placed in the transient protection path.

## Evidence hierarchy
`hardware_validated` means the evidence package has documented hardware identity,
instrumentation, calibration, test procedure, environment, reviewer, and signed
result. This code does not confer that status.
`field_observed`, `experimental`, `synthetic`, and `unknown` must remain distinct.

## Fail-safe behavior
Missing, stale, contradictory, identity-mismatched, or context-free telemetry must
reduce support and trigger abstention or human review. Distinct source IDs are not
proof of physically independent sensors; that requires verified installation and
sensor-topology records. Never convert missing data
into a normal-state assumption.

## Validation required before operational use
1. Independent safety engineering review.
2. CNC and drive vendor review.
3. Sensor calibration and traceability.
4. Hardware-in-the-loop tests on a guarded test setup.
5. Fault injection and communication-loss testing.
6. Cybersecurity threat model and penetration testing.
7. Signed acceptance by the machine owner and responsible safety personnel.
