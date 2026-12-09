"""Experimental, offline analysis of derived eye-tracking measurements."""

import json
import math
import re

__all__ = ["load_session", "summarize"]

PROVENANCE = (
    "participant_code", "session_id", "device_profile_id", "android_api_version",
    "app_version", "app_commit", "estimator_version", "calibration_version",
    "orientation", "protocol_version", "target_set_version", "timing_domain",
)
STATUSES = {"valid", "missing", "invalid", "tracking_lost"}


def _object(value, required, optional=()):
    if not isinstance(value, dict):
        raise ValueError("expected an object")
    if any(not isinstance(key, str) for key in value):
        raise ValueError("object keys must be strings")
    missing = set(required) - value.keys()
    extra = value.keys() - set(required) - set(optional)
    if missing or extra:
        raise ValueError(f"unexpected fields: missing={sorted(missing)}, extra={sorted(extra)}")
    return value


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected a nonempty string")


def _int(value, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError("expected an integer in range")


def _number(value):
    if type(value) not in (int, float):
        raise ValueError("expected a finite number")
    try:
        if not math.isfinite(value):
            raise ValueError("expected a finite number")
    except OverflowError as exc:
        raise ValueError("expected a finite number") from exc


def _point(value, target=False):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError("expected an x/y pair")
    for x in value:
        _number(x)
        if target and not 0 <= x <= 1:
            raise ValueError("target coordinates must be in [0, 1]")


def _targets(value):
    if not isinstance(value, list) or not value:
        raise ValueError("expected a nonempty target list")
    result = {}
    for item in value:
        _object(item, ("id", "xy"))
        _text(item["id"])
        _point(item["xy"], target=True)
        if item["id"] in result:
            raise ValueError("duplicate target ID")
        result[item["id"]] = item["xy"]
    return result


def _hash(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value):
        raise ValueError("expected lowercase SHA-256 digest")


def _calibration_v2(c, targets, provenance):
    if c["version"] != provenance["calibration_version"]:
        raise ValueError("calibration version conflicts with provenance")
    start, end = c["start_ns"], c["end_ns"]
    _int(start)
    _int(end)
    if start > end:
        raise ValueError("reversed calibration interval")
    for digest in _object(c["hashes"], ("software", "model", "config")).values():
        _hash(digest)
    if c["parameters_sha256"] is not None:
        _hash(c["parameters_sha256"])
    elif c["status"] == "valid":
        raise ValueError("valid calibration requires parameter digest")
    diagnostics = c["diagnostics"]
    if not isinstance(diagnostics, dict) or not diagnostics:
        raise ValueError("expected nonempty numeric diagnostics")
    for name, value in diagnostics.items():
        _text(name)
        _number(value)
    records = c["records"]
    if not isinstance(records, list):
        raise ValueError("expected calibration record list")
    previous = -1
    accepted = set()
    for record in records:
        _object(record, ("timestamp_ns", "target_id", "accepted", "xy"), ("reason",))
        timestamp = record["timestamp_ns"]
        _int(timestamp)
        if not start <= timestamp <= end or timestamp <= previous:
            raise ValueError("calibration record timestamp outside interval or nonincreasing")
        previous = timestamp
        _text(record["target_id"])
        if record["target_id"] not in targets:
            raise ValueError("unknown calibration target")
        if type(record["accepted"]) is not bool:
            raise ValueError("accepted must be boolean")
        if record["accepted"]:
            _point(record["xy"])
            if "reason" in record:
                raise ValueError("accepted record cannot have rejection reason")
            accepted.add(record["target_id"])
        else:
            if record["xy"] is not None:
                _point(record["xy"])
            _text(record.get("reason"))
    if c["status"] == "valid" and accepted != set(targets):
        raise ValueError("valid calibration requires accepted records for every target")
    return end


def _validate(session):
    _object(session, ("schema_version", "provenance", "coordinate_frame",
                      "calibration", "evaluation_targets", "samples"), ("coordinate_convention",))
    version = session["schema_version"]
    if type(version) is not int or version not in (1, 2):
        raise ValueError("unsupported schema version")
    if session["coordinate_frame"] != "screen_normalized":
        raise ValueError("unsupported coordinate frame")
    if version == 2:
        convention = _object(session.get("coordinate_convention"),
                             ("origin", "x_direction", "y_direction", "mirrored"))
        if ((convention["origin"], convention["x_direction"], convention["y_direction"])
                != ("top_left", "right", "down") or convention["mirrored"] is not False):
            raise ValueError("unsupported coordinate convention")
    elif "coordinate_convention" in session:
        raise ValueError("coordinate convention requires schema v2")
    p = _object(session["provenance"], PROVENANCE + ("screen_width_px", "screen_height_px"))
    for key in PROVENANCE:
        _text(p[key])
    for key in ("screen_width_px", "screen_height_px"):
        _int(p[key], 1)
    if p["orientation"] not in ("portrait", "landscape"):
        raise ValueError("unsupported orientation")

    calibration_fields = ("id", "status", "targets")
    if version == 2:
        calibration_fields += ("version", "start_ns", "end_ns", "hashes",
                               "parameters_sha256", "diagnostics", "records")
    c = _object(session["calibration"], calibration_fields)
    _text(c["id"])
    if c["status"] not in ("valid", "failed"):
        raise ValueError("invalid calibration status")
    calibration_targets = _targets(c["targets"])
    evaluation_targets = _targets(session["evaluation_targets"])
    if calibration_targets.keys() & evaluation_targets.keys():
        raise ValueError("calibration and evaluation target IDs overlap")
    if {tuple(xy) for xy in calibration_targets.values()} & {tuple(xy) for xy in evaluation_targets.values()}:
        raise ValueError("calibration and evaluation positions overlap")

    calibration_end = _calibration_v2(c, calibration_targets, p) if version == 2 else -1
    samples = session["samples"]
    if not isinstance(samples, list):
        raise ValueError("expected a sample list")
    previous = calibration_end
    for sample in samples:
        _object(sample, ("timestamp_ns", "target_id", "status", "xy"),
                ("reason", "confidence", "face_valid", "eye_valid"))
        timestamp = sample["timestamp_ns"]
        _int(timestamp)
        if timestamp <= previous:
            raise ValueError("timestamps must strictly increase")
        previous = timestamp
        _text(sample["target_id"])
        if sample["target_id"] not in evaluation_targets:
            raise ValueError("unknown evaluation target")
        status = sample["status"]
        _text(status)
        if status not in STATUSES:
            raise ValueError("unknown sample status")
        for flag in ("face_valid", "eye_valid"):
            if flag in sample and type(sample[flag]) is not bool:
                raise ValueError("validity flags must be booleans")
        if "confidence" in sample:
            _number(sample["confidence"])
            if not 0 <= sample["confidence"] <= 1:
                raise ValueError("confidence must be in [0, 1]")
        if status == "valid":
            if c["status"] != "valid" or any(sample.get(f) is False for f in ("face_valid", "eye_valid")):
                raise ValueError("valid sample conflicts with validity flags")
            _point(sample["xy"])
            if "reason" in sample:
                raise ValueError("valid sample cannot have a failure reason")
            target = evaluation_targets[sample["target_id"]]
            if not math.isfinite(math.dist(sample["xy"], target)):
                raise ValueError("pointwise error is not finite")
        else:
            if sample["xy"] is not None:
                raise ValueError("unusable sample must have null coordinates")
            _text(sample.get("reason"))
    return evaluation_targets


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError(f"non-standard JSON constant: {value}")


def load_session(text: str) -> dict:
    """Parse and validate a neutral v1 or v2 JSON session; raise ValueError on invalid input."""
    if not isinstance(text, str):
        raise ValueError("expected JSON text")
    try:
        session = json.loads(text, object_pairs_hook=_unique_pairs, parse_constant=_reject_constant)
    except RecursionError as exc:
        raise ValueError("JSON nesting exceeds parser limit") from exc
    _validate(session)
    return session


def _percentile(ordered, q):
    if not ordered:
        return None
    rank = (len(ordered) - 1) * q
    lo = int(rank)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (rank - lo)


def summarize(session: dict) -> dict:
    """Return descriptive run metrics in normalized coordinate units, never imputed."""
    targets = _validate(session)
    rows = []
    counts = dict.fromkeys(sorted(STATUSES), 0)
    for sample in session["samples"]:
        status = sample["status"]
        counts[status] += 1
        if status == "valid":
            rows.append({
                "timestamp_ns": sample["timestamp_ns"],
                "target_id": sample["target_id"],
                "error": math.dist(sample["xy"], targets[sample["target_id"]]),
            })
    errors = sorted(row["error"] for row in rows)
    n = len(session["samples"])
    return {
        "error_unit": "normalized_screen_coordinate",
        "sample_count": n,
        "status_counts": counts,
        "valid_sample_fraction": counts["valid"] / n if n else None,
        "tracking_loss_fraction": counts["tracking_lost"] / n if n else None,
        "calibration_failed": session["calibration"]["status"] == "failed",
        "pointwise_errors": rows,
        "median_error": _percentile(errors, 0.5),
        "p90_error": _percentile(errors, 0.9),
        "p95_error": _percentile(errors, 0.95),
    }
