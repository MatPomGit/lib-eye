# Development installation

Use a checked-out, pinned revision and Python >=3.11. The source example in README.md works with PYTHONPATH=src. For an isolated package check, use a fresh venv and run python -m pip install . from that revision; then import lib_eye outside the source tree. CI builds the sdist and wheel, installs the wheel without network access and imports it outside checkout; exact-SHA evidence is pending, and there is no approved release or published package.
