"""Experimental, offline analysis of derived eye-tracking measurements."""

import json
import math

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


def _validate(session):
    _object(session, ("schema_version", "provenance", "coordinate_frame",
                      "calibration", "evaluation_targets", "samples"))
    if type(session["schema_version"]) is not int or session["schema_version"] != 1:
        raise ValueError("unsupported schema version")
    if session["coordinate_frame"] != "screen_normalized":
        raise ValueError("unsupported coordinate frame")
    p = _object(session["provenance"], PROVENANCE + ("screen_width_px", "screen_height_px"))
    for key in PROVENANCE:
        _text(p[key])
    for key in ("screen_width_px", "screen_height_px"):
        _int(p[key], 1)
    if p["orientation"] not in ("portrait", "landscape"):
        raise ValueError("unsupported orientation")

    c = _object(session["calibration"], ("id", "status", "targets"))
    _text(c["id"])
    if c["status"] not in ("valid", "failed"):
        raise ValueError("invalid calibration status")
    calibration_targets = _targets(c["targets"])
    evaluation_targets = _targets(session["evaluation_targets"])
    if calibration_targets.keys() & evaluation_targets.keys():
        raise ValueError("calibration and evaluation target IDs overlap")
    if {tuple(xy) for xy in calibration_targets.values()} & {tuple(xy) for xy in evaluation_targets.values()}:
        raise ValueError("calibration and evaluation positions overlap")

    samples = session["samples"]
    if not isinstance(samples, list):
        raise ValueError("expected a sample list")
    previous = -1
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
    """Parse and validate a neutral v1 JSON session; raise ValueError on invalid input."""
    if not isinstance(text, str):
        raise ValueError("expected JSON text")
    session = json.loads(text, object_pairs_hook=_unique_pairs, parse_constant=_reject_constant)
    _validate(session)
    return session


def _percentile(values, q):
    if not values:
        return None
    ordered = sorted(values)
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
    errors = [row["error"] for row in rows]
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
