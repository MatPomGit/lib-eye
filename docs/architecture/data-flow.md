# Data flow

Derived JSON text supplied by caller → strict parser and semantic validation → in-memory session → descriptive metrics. The parser rejects unknown fields, duplicate keys and nonfinite estimates. No file I/O, network, telemetry or raw imagery processing occurs in the library. Caller controls input size, storage, access and retention; pseudonymous provenance is still potentially personal data. Only synthetic samples belong in Git. Hardware and APP export mapping are unverified.

V2 calibration observations, provenance digests and diagnostics remain in memory. The caller must transform coordinates into the explicit display convention and verify the external calibration evidence.
