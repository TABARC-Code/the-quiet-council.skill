"""
temporal.py — The Quiet Council v3.2.1
Temporal sensitivity: decay classes, source date extraction,
confidence penalties, and stale-fact detection for ST-5b.

Author: TABARC-Code
Part of: the-quiet-council skill
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path


DOMAIN_DECAY_DEFAULTS = {
    "SCIENTIFIC_MEDICAL":  "MEDIUM",
    "LEGAL_REGULATORY":    "FAST",
    "TECHNOLOGY_AI":       "FAST",
    "POLITICAL":           "BREAKING",
    "ECONOMIC_FINANCIAL":  "FAST",
    "SOCIAL_CULTURAL":     "SLOW",
    "GENERAL":             "MEDIUM",
}

# Penalty multipliers per decay class: (years_threshold, penalty_per_period, period_years)
DECAY_PARAMS = {
    "STABLE":   (999,  0.000, 1.0),
    "SLOW":     (5,    0.010, 5.0),
    "MEDIUM":   (3,    0.033, 3.0),
    "FAST":     (1,    0.080, 1.0),
    "BREAKING": (0.5,  0.150, 0.5),
}


def extract_source_date(url: str) -> str | None:
    """
    Heuristic date extraction from URL patterns.
    Returns ISO date string (YYYY-MM-DD) or None.
    Priority: URL date path > arXiv ID > None.
    """
    # /2024/03/15/ or /2024/03/ or ?date=2024-03-15
    m = re.search(r"/(20\d{2})/(\d{2})(?:/(\d{2}))?", url)
    if m:
        y, mo, day = m.group(1), m.group(2), m.group(3) or "01"
        try:
            datetime.date(int(y), int(mo), int(day))
            return f"{y}-{mo}-{day}"
        except ValueError:
            pass

    # arXiv: 2412.NNNNN -> Dec 2024
    m = re.search(r"arxiv\.org/(?:abs|pdf)/(\d{2})(\d{2})\.", url)
    if m:
        year = int(m.group(1)) + 2000
        month = int(m.group(2))
        if 1 <= month <= 12:
            return f"{year}-{month:02d}-01"

    return None


UNKNOWN_DATE_MULTIPLIER = 0.85
PENALTY_FLOOR = 0.40


def _multiplier(source_date, decay_class, current_date=None):
    """
    Return (multiplier, years_old, label). years_old is None when the date is
    missing or unreadable; label is UNKNOWN_DATE, INVALID_DATE or OK.
    """
    today = current_date or datetime.date.today().isoformat()
    if source_date is None:
        return UNKNOWN_DATE_MULTIPLIER, None, "UNKNOWN_DATE"
    try:
        years_old = (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(source_date)).days / 365.25
    except ValueError:
        return UNKNOWN_DATE_MULTIPLIER, None, "INVALID_DATE"
    threshold, rate, period = DECAY_PARAMS.get(decay_class, DECAY_PARAMS["MEDIUM"])
    if years_old <= threshold:
        return 1.0, years_old, "OK"
    periods_past = (years_old - threshold) / period
    return max(PENALTY_FLOOR, 1.0 - rate * periods_past), years_old, "OK"


def temporal_penalty_fraction(source_date, decay_class, current_date=None) -> float:
    """Penalty as a fraction (0.15 = 15%). Unknown or invalid dates cost 15%."""
    mult, _, _ = _multiplier(source_date, decay_class, current_date)
    return round(1.0 - mult, 4)


def apply_temporal_penalty(
    base_confidence: float,
    source_date: str | None,
    decay_class: str,
    current_date: str | None = None,
) -> tuple[float, str]:
    """
    Apply temporal decay penalty to a confidence score.
    Returns (adjusted_confidence, penalty_note).
    """
    mult, years_old, label = _multiplier(source_date, decay_class, current_date)
    adjusted = round(base_confidence * mult, 4)
    if label == "UNKNOWN_DATE":
        return adjusted, "UNKNOWN_DATE: treated as potentially stale (15% penalty)"
    if label == "INVALID_DATE":
        return adjusted, "INVALID_DATE: treated as potentially stale (15% penalty)"
    if mult == 1.0:
        return adjusted, f"{decay_class}: within freshness threshold ({years_old:.1f}y old)"
    return adjusted, f"{decay_class}: {years_old:.1f}y old, penalty {round((1.0 - mult) * 100, 1)}%"


def check_confirmed_facts_staleness(
    confirmed_facts: list[dict],
    domain_class: str,
    stale_threshold_pct: float = 20.0,
) -> list[dict]:
    """
    Review confirmed facts from the knowledge graph.
    Returns those whose temporal penalty exceeds stale_threshold_pct.
    These should be flagged as FLAG_FOR_RECONFIRMATION at ST-2.
    """
    decay_class = DOMAIN_DECAY_DEFAULTS.get(domain_class, "MEDIUM")
    stale = []
    for fact in confirmed_facts:
        source_date = fact.get("date") or fact.get("established")
        _, note = apply_temporal_penalty(1.0, source_date, decay_class)
        if temporal_penalty_fraction(source_date, decay_class) * 100 >= stale_threshold_pct:
            stale.append({**fact, "staleness_note": note, "status": "FLAG_FOR_RECONFIRMATION"})
    return stale


def apply_temporal_to_registry(
    source_registry: list[dict],
    domain_class: str,
) -> list[dict]:
    """
    Apply temporal penalties to every source in the registry.
    Modifies in place and returns the updated list.
    """
    decay_class = DOMAIN_DECAY_DEFAULTS.get(domain_class, "MEDIUM")
    for entry in source_registry:
        url = entry.get("url", "")
        source_date = entry.get("source_date") or extract_source_date(url)
        entry["source_date"] = source_date
        entry["decay_class"] = decay_class
        _, note = apply_temporal_penalty(1.0, source_date, decay_class)
        entry["temporal_penalty"] = temporal_penalty_fraction(source_date, decay_class)
        entry["temporal_note"] = note
    return source_registry


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Quiet Council — temporal layer")
    parser.add_argument("--registry-file", required=True)
    parser.add_argument("--domain-class", default="GENERAL")
    parser.add_argument("--result-file", required=True)
    args = parser.parse_args()

    registry = json.loads(Path(args.registry_file).read_text())
    updated = apply_temporal_to_registry(registry, args.domain_class)
    Path(args.result_file).write_text(json.dumps(updated, indent=2), encoding="utf-8")
    flagged = sum(1 for e in updated if e.get("temporal_penalty", 0) > 0.15)
    print(json.dumps({"sources_penalised": flagged, "domain_decay": args.domain_class}))
