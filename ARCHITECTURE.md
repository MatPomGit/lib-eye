# lib-eye architecture

Experimental v0.1.0: an offline, standard-library Python core owns the neutral derived-gaze contract and descriptive metrics. The boundary is JSON text in, validated session in memory, summary dictionary out. Acquisition, hardware SDKs, calibration fitting, network, storage and UI belong to separate layers.

[Components](docs/architecture/components.md) · [Data flow](docs/architecture/data-flow.md) · [Distribution](docs/architecture/distribution.md) · [API](docs/contracts.md) · [ADR](docs/adr/README.md).

Consumers reference a pinned revision or approved release. No research snapshot changes automatically. Public Pages use only the separately approved pages/ source. Release, hardware validation and publication remain independent gates.
