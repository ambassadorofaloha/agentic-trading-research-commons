"""Small deterministic validation reference, not a trading engine.

All monetary quantities are exact integer cents, all holdings integer shares.
The deliberately narrow fixture rejects unsupported corporate action terms.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any


def _integer(value: Any, name: str, *, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def replay(case: dict) -> list[dict]:
    """Replay the ordered fixture and return every marked equity checkpoint."""
    securities = [item["id"] for item in case["securities"]]
    known = set(securities)
    if len(known) != len(securities) or not all(known):
        raise ValueError("security IDs must be unique and nonempty")
    cash = _integer(case["initial"]["cash_cents"], "cash_cents")
    positions = {
        sid: _integer(qty, "shares", minimum=1)
        for sid, qty in case["initial"]["positions"].items()
    }
    if not set(positions) <= known:
        raise ValueError("unknown opening security")
    marks = {
        sid: _integer(price, "initial price")
        for sid, price in case["initial"].get("marks_cents", {}).items()
    }
    if not marks.keys() <= known:
        raise ValueError("unknown opening mark")
    retired: set[str] = set()
    seen: set[str] = set()
    checkpoints = []

    for event in case["events"]:
        event_id, sid, kind = event["id"], event["security_id"], event["type"]
        if not event_id or event_id in seen:
            raise ValueError("missing or duplicate event ID")
        seen.add(event_id)
        if sid not in known or sid in retired:
            raise ValueError("unknown or retired security")

        if kind == "mark":
            marks[sid] = _integer(event["price_cents"], "price_cents")
        elif kind in {"cash_exit", "bankruptcy_exit"}:
            # Explicit settlement is required, even if zero. Missing is not zero.
            amount = _integer(event.get("cash_per_share_cents"), "cash_per_share_cents")
            cash += positions.pop(sid, 0) * amount
            retired.add(sid)
            marks.pop(sid, None)
        elif kind == "stock_exit":
            successor = event["successor_id"]
            if successor not in known or successor in retired or successor == sid:
                raise ValueError("invalid replacement security")
            num = _integer(event["ratio_numerator"], "ratio_numerator", minimum=1)
            den = _integer(event["ratio_denominator"], "ratio_denominator", minimum=1)
            quantity = positions.get(sid, 0)
            new_shares, remainder = divmod(quantity * num, den)
            if remainder:
                raise ValueError("fractional delivery requires explicit cash-in-lieu rules")
            positions.pop(sid, None)
            if new_shares:
                positions[successor] = positions.get(successor, 0) + new_shares
            retired.add(sid)
            marks.pop(sid, None)
        else:
            raise ValueError(f"unsupported event type: {kind}")

        if not positions.keys() <= marks.keys():
            raise ValueError("unpriced holding at checkpoint")
        checkpoints.append({
            "cash_cents": cash,
            "positions": dict(sorted(positions.items())),
            "equity_cents": cash + sum(qty * marks[s] for s, qty in positions.items()),
        })
    return checkpoints


def _timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must contain an explicit offset")
    return parsed


def fundamental_as_of(revisions: list[dict], security_id: str, metric: str,
                      period: str, cutoff: str) -> int | None:
    """Select only revisions available by cutoff, preserving earlier releases."""
    t = _timestamp(cutoff)
    keyed = {}
    for row in revisions:
        if (row["security_id"], row["metric"], row["period"]) != (security_id, metric, period):
            continue
        available = _timestamp(row["available_at"])
        value = row["value"]
        if type(value) is not int:
            raise ValueError("fixture fundamentals must be integer")
        if available in keyed and keyed[available] != value:
            raise ValueError("conflicting revisions at identical availability time")
        keyed[available] = value
    eligible = [available for available in keyed if available <= t]
    return keyed[max(eligible)] if eligible else None


def coverage_summary(observed: list[dict], reference: list[dict]) -> list[dict]:
    """Compare declared independent universe IDs by year/exchange.

    This checks inventory, not price completeness or the correctness of source data.
    Empty or incomplete reference rows must not be treated as comprehensive.
    """
    def group(rows: list[dict]) -> dict:
        result: dict = {}
        for row in rows:
            group_key = (_integer(row["year"], "year", minimum=1), row["exchange"])
            sid = row["security_id"]
            inactive = row["currently_inactive"]
            if not sid or not group_key[1] or type(inactive) is not bool:
                raise ValueError("invalid universe row")
            bucket = result.setdefault(group_key, {})
            if sid in bucket:
                raise ValueError("duplicate security in year/exchange")
            bucket[sid] = inactive
        return result

    actual, target = group(observed), group(reference)
    summary = []
    for year, exchange in sorted(actual.keys() | target.keys()):
        obs, ref = actual.get((year, exchange), {}), target.get((year, exchange), {})
        summary.append({
            "year": year, "exchange": exchange,
            "observed": len(obs), "reference": len(ref),
            "inactive_observed": sum(obs.values()),
            "inactive_reference": sum(ref.values()),
            "missing_ids": sorted(ref.keys() - obs.keys()),
            "extra_ids": sorted(obs.keys() - ref.keys()),
            "status_conflicts": sorted(sid for sid in obs.keys() & ref.keys() if obs[sid] != ref[sid]),
            "coverage_fraction": (len(obs.keys() & ref.keys()), len(ref)) if ref else None,
        })
    return summary
