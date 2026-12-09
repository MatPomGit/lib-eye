# Dependencies

Runtime: Python >=3.11, standard library only. Build backend requirements are pinned solely in pyproject.toml under build-system.requires; the isolated PEP 517 frontend resolves them automatically. Setuptools provides wheel generation directly; the separate wheel package is unnecessary (see [upstream quickstart](https://setuptools.pypa.io/en/stable/userguide/quickstart.html)). No runtime lockfile is necessary for third-party packages because there are none. Build-tool transitive dependency audit and interpreter/platform qualification remain release gates. Existing CI uses its separately pinned actions and MkDocs 1.6.1.

CI package build frontend: build 1.2.2.post1, pinned in CI, separately from backend and runtime. Transitive frontend dependencies remain subject to release audit.
