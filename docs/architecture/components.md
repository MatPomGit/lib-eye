# Components

| Module | Responsibility | API |
| --- | --- | --- |
| lib_eye | Strict neutral JSON validation and descriptive run metrics | load_session, summarize |

Source: [lib_eye](../../src/lib_eye/__init__.py). The internal validator is shared by both entrypoints. [API and units](../contracts.md). No adapter or acquisition layer is implemented.

Schema v2 adds explicit screen-axis convention and structural calibration record validation; legacy v1 remains accepted. Calibration fitting and hash authenticity checks are outside the core.
