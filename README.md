# lib-eye

Experimental Python library for offline analysis of derived eye-tracking measurements. Author: Mateusz Pomianek. Source version 0.2.0, unreleased.

## Development usage

Python 3.11 or newer; no runtime dependencies. From a checked-out revision:

```bash
PYTHONPATH=src python -c "from pathlib import Path; from lib_eye import load_session, summarize; print(summarize(load_session(Path('examples/synthetic_session.json').read_text())))"
python -m unittest discover -s tests -v
python scripts/validate_repository.py --phase scaffold
python scripts/validate_documentation.py
python scripts/validate_pages.py
```

The neutral JSON format supports legacy v1 and v2 with explicit axes and calibration records; it distinguishes calibration and evaluation targets, records provenance and timestamps, and represents missing estimates explicitly. Metrics include pointwise Euclidean error in normalized coordinate units, median, P90/P95, valid-sample and explicit tracking-loss fractions. Synthetic data only in the repository. No hardware validation, released package or consumer integration is claimed.

[API and units](docs/contracts.md) · [Architecture](ARCHITECTURE.md) · [Roadmap](ROADMAP.md) · [Compatibility](docs/compatibility.md) · [Dependencies](docs/dependencies.md) · [Privacy](docs/privacy.md) · [Release gates](docs/releases.md).

Own code and documentation: [Apache-2.0](LICENSE).
