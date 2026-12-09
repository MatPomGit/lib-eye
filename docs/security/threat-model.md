# Threat model

Scope: offline neutral JSON importer and metrics; qualitative engineering assessment, not an independent security audit. Assets: derived gaze, provenance, calibration evidence, integrity of descriptive results. Boundary: untrusted JSON or Python dictionary enters parser; caller receives in-memory data. No network or storage in the core.

| Scenario | Likelihood / impact | Control and evidence | Residual risk |
| --- | --- | --- | --- |
| Malformed data / mixed keys / NaN | Medium / high | Strict field, type and finite-value checks; negative regression tests | Input size limits belong to caller |
| Incorrect axes or calibration chronology | Medium / high | Explicit v2 convention, target separation, monotonic chronology; synthetic tests | Legacy v1 frame and actual producer transforms unverified |
| Forged calibration hashes/provenance | Medium / high | Digest format and version consistency | Authenticity and parameters require external verification |
| Personal data in permitted strings | Medium / high | No I/O or telemetry; synthetic-only repository | Caller must pseudonymize, restrict access and govern retention |
| Dependency compromise | Low / high | No runtime packages; pinned build tools; isolated CI | Build-tool transitive audit and licenses pending |
| Unapproved distribution | Low / high | Release gate closed; no upload or deployment | Independent review and authorization pending |

Test evidence must be tied to exact SHA. Hardware validation and external consumer mapping remain separate. See [privacy](../privacy.md), [supply chain](supply-chain.md) and [SECURITY](../../SECURITY.md).
