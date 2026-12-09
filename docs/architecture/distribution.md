# Distribution

Python 3.11+, src layout and PEP 517 setuptools backend declared in pyproject.toml. No runtime dependencies. CI builds sdist and wheel from sdist, checks wheel installation in a separate venv and logs hashes without uploads; integrated baseline verified (see testing.md); PR #7 predecessor verified; E4 toolchain verification pending; no release or registry publication. Backend tools are pinned only in pyproject.toml and resolved by the isolated PEP 517 frontend; their supply-chain audit remains a release gate.
