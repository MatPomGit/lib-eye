# Supply chain

The Python runtime uses the standard library only. PEP 517 build dependencies are declared and pinned in pyproject.toml (setuptools and wheel); transitive build requirements, license review, provenance and vulnerability audit remain unverified. No registry tokens or publishing operations are required for synthetic tests. Release requires independent review, clean installation, hash and owner approval.

The CI build frontend is pinned to build 1.2.2.post1. Isolated build and clean wheel installation are configured; exact-SHA evidence and full dependency audit remain separate.
