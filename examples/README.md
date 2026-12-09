# Synthetic examples

[synthetic_session.json](synthetic_session.json) is fabricated data for testing the neutral schema. It contains two valid estimates, one explicit missing slot, and one explicit tracking-loss slot. See [README](../README.md) for execution. It is not a recorded APP export.

The fixture preserves legacy v1 for compatibility tests; synthetic v2 sessions with calibration evidence are constructed in tests/test_gaze.py. No real calibration digests are asserted.
