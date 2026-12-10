# Industrial deployment and certification readiness

**Status: not certified; no conformity assessment has been performed.** This file is a preparation checklist, not a certificate, declaration of conformity, or legal determination.

## Product classification and intended use

Document the product as an advisory condition-monitoring / benchmarking system. Identify every interface, sensor, power supply, enclosure, mounting method, network connection, user role, alarm and output. Explicitly prohibit machine control, safety-function substitution, interlock bypass, E-stop control and automatic feed/speed writes. If a future version adds any control function, stop this readiness path and conduct a new machine risk assessment before implementation.

## Standards and assessment topics to review with a qualified conformity specialist

Applicability depends on the final product, jurisdiction, installation, intended use and whether it is supplied as machinery, an accessory, measurement equipment or software. Do not claim compliance merely because a checklist references a standard.

- Machinery risk assessment and risk reduction: ISO 12100.
- Electrical equipment of machines: IEC 60204-1, where applicable to the installation/product boundary.
- CNC machine-specific safety requirements: applicable parts of ISO 16090, based on machine type and scope.
- Safety-related control systems: ISO 13849-1 / IEC 62061 only if any part of the product is claimed to perform a safety function; the current design explicitly must not do so.
- Functional safety lifecycle: IEC 61508 may be relevant to safety-related electronic/electrical/programmable functions; it is not automatically applicable to an advisory-only monitor.
- Industrial cybersecurity: IEC 62443 series, selecting relevant product/system requirements with the integrator.
- EMC, radio, electrical safety, environmental, enclosure/IP and regional regulatory requirements based on the final hardware, radio modules and sales markets.

Have a qualified specialist confirm current editions, harmonised/adopted versions, legal applicability and required test laboratories for each target market before making a compliance claim.

## Technical file / evidence package

- Product description, intended use, prohibited use and system boundary.
- System architecture, data flow, interfaces, ports, protocols and network trust boundaries.
- Hardware BOM, schematics, PCB files, enclosure drawings, wiring, grounding and protective measures.
- Firmware/software versions, SBOM, build reproducibility, signing and update/rollback process.
- Hazard identification, risk assessment, residual-risk register and user warnings.
- EMC, ESD, surge, EFT/burst, conducted/radiated emissions and immunity reports as applicable.
- Electrical, thermal, vibration, ingress protection and environmental reports as applicable.
- Cybersecurity threat model, vulnerability handling, access control, logging, secure update and incident response.
- Calibration, measurement uncertainty, sensor placement and maintenance instructions.
- Hardware validation protocol and signed test reports, including failures and deviations.
- Installation, operation, maintenance, decommissioning and training documentation.
- Supplier declarations, certificates and traceability for critical components.

## External assessment workflow

1. Freeze intended use, product boundary, hardware revision and target markets.
2. Engage a competent machine integrator and conformity-assessment specialist; determine whether a notified/accredited laboratory or other third-party assessment is required.
3. Complete risk assessment and applicability matrix before lab testing.
4. Build representative production hardware and a reproducible software release.
5. Perform pre-compliance EMC/electrical/environmental tests, then formal tests required by the selected route.
6. Close nonconformities with documented corrective actions and regression tests.
7. Obtain required independent reports, declarations and approvals from the legally responsible manufacturer/integrator.
8. Maintain configuration control, change-impact review, field monitoring and periodic reassessment.

## Release rule

Do not label the product `certified`, `CE marked`, `SIL rated`, `PL rated`, `safety approved`, or `industrial certified` until the responsible legal entity has completed the applicable conformity route and holds the required evidence. This project currently has no such evidence.
