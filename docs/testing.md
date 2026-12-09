# Tests and evidence

Baseline [run 48392525401](https://github.com/MatPomGit/lib-eye/actions/runs/48392525401), SHA 2f19dafeba10fc74141036d9bdc70c6b974e0791: 68/68 tests; package build NOT_RUN at that revision. Integrated E8.0 [push run 48395860779](https://github.com/MatPomGit/lib-eye/actions/runs/48395860779), SHA bdee5c1ed53c8a6109134fd83148480429f6e329: 74/74 tests, validators, sdist/wheel build, isolated wheel installation, pip check, installed API and Pages inspection PASS. See [runbook](runbook.md) for hashes and environment.

PR #7 changes backend build requirements and CI isolation; fresh exact-SHA CI is required. No runtime API changes, no hardware or real APP test claimed. No uploaded artifacts, no cache and no deployment. Record SHA, environment, commands, results and limitations. Independent review, dependency/license audit and owner release approval remain separate.
