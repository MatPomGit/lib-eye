# Distribution

Python 3.11+, src layout and PEP 517 setuptools backend declared in pyproject.toml. No runtime dependencies. CI builds sdist and wheel from sdist, checks wheel installation in a separate venv and logs hashes without uploads; exact-SHA verification pending; no release or registry publication. Build tools are version-pinned; their supply-chain audit remains a release gate.
