# Supply chain

The Python runtime uses the standard library only. PEP 517 build dependencies are declared and pinned in pyproject.toml (setuptools only; the backend implements wheel generation); transitive build requirements, license review, provenance and vulnerability audit remain unverified. No registry tokens or publishing operations are required for synthetic tests. Release requires independent review, clean installation, hash and owner approval.

The CI build frontend is pinned to build 1.2.2.post1. PEP 517 isolation resolves the backend pins directly from pyproject.toml; CI no longer duplicates them. Integrated baseline and PR #7 predecessor build/clean install passed (see testing.md); the E4 toolchain requires exact-SHA verification. Removing the standalone wheel avoids the exposed wheel convert path (GHSA-vgq5-9859-3mmw) in that dependency; this is dependency minimization, not a complete vulnerability audit. Full dependency audit remains separate.
