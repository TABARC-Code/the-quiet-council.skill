# Temporal Sensitivity Layer

Part of: the-quiet-council v3.2.1
Load when: Phase ST-5b — after citation harvest, before contradiction mapping.
New in: v3.0.0 (Kaizen pass 8)

---

## Purpose

Not all facts decay at the same rate. A confirmed finding about the boiling point
of water doesn't need a recency check. A confirmed finding about the regulatory
status of a particular AI model very much does.

The original Council treated all sources as equally current. That's a mistake
that produces false confidence in fast-moving domains. A 2021 source on
cryptocurrency regulation cited alongside a 2025 source on the same topic is
not equally valid. The temporal layer tags every fact and source with a decay
class, applies a recency-weighted confidence penalty where warranted, and
flags stale facts — including stale confirmed facts in the knowledge graph.

---

## Decay classes

```
STABLE      — Mathematical, physical, logical, deep historical facts.
              Little or no recency weighting needed.
              Examples: scientific constants, ancient history, established theory.
              Penalty multiplier: 1.0 (no penalty)

SLOW        — Long-arc social, institutional, and cultural patterns.
              Decade-scale relevance. Source should be within 10 years.
              Examples: demographic trends, constitutional law, long-run economics.
              Penalty multiplier: 0.95 per 5 years beyond source date

MEDIUM      — Policy, technology landscape, market dynamics.
              5-year relevance window. Sources beyond 5 years flagged.
              Examples: regulatory frameworks, platform capabilities, market share.
              Penalty multiplier: 0.90 per 3 years beyond source date

FAST        — Technology specifications, political situations, financial data,
              company status, legal proceedings in progress.
              1-2 year relevance window. Sources beyond 2 years flagged.
              Examples: AI model capabilities, election outcomes, interest rates.
              Penalty multiplier: 0.80 per year beyond source date

BREAKING    — Actively evolving: ongoing conflict, live legislation, active cases,
              recent product releases. Sources more than 6 months old are suspect.
              Flag explicitly in synthesis. Recommend recency_filter: "month".
              Penalty multiplier: 0.70 per 6 months beyond source date
```

---

## Domain-to-decay default mapping

```python
DOMAIN_DECAY_DEFAULTS = {
    "SCIENTIFIC_MEDICAL":  "MEDIUM",    # studies can age fast; replication takes time
    "LEGAL_REGULATORY":    "FAST",      # law changes; jurisdiction-dependent
    "TECHNOLOGY_AI":       "FAST",      # the field moves rapidly
    "POLITICAL":           "BREAKING",  # situations evolve constantly
    "ECONOMIC_FINANCIAL":  "FAST",      # markets and policies shift
    "SOCIAL_CULTURAL":     "SLOW",      # deep patterns; slow change
    "HISTORICAL":          "STABLE",    # the past is the past
    "PHILOSOPHICAL":       "STABLE",    # concepts don't expire
    "GENERAL":             "MEDIUM"     # conservative default
}
```

Individual facts can override the domain default if the researcher flags
explicitly that a fact is time-sensitive or unusually stable.

---

## Source date extraction

```python
def extract_source_date(url: str, content: str) -> str | None:
    """
    Attempt to extract publication date from URL or content.
    Returns ISO date string or None if can't determine.

    Priority order:
    1. URL date pattern (e.g. /2024/03/15/ or ?date=2024-03)
    2. Content metadata (pubdate, datePublished, article:published_time)
    3. Domain-specific patterns (arxiv.org/abs/2412.NNNNN -> Dec 2024)
    4. None (unknown date — treat conservatively)
    """
    pass
```

When source date is None: treat as MEDIUM decay, flag as UNKNOWN_DATE in the
confidence dashboard. Never assume a source is current because it wasn't dated.

---

## Confidence penalty calculation

```python
def apply_temporal_penalty(
    base_confidence: float,
    source_date: str | None,
    decay_class: str,
    current_date: str
) -> tuple[float, str]:
    """
    Returns (adjusted_confidence, penalty_note)
    """
    if source_date is None:
        return base_confidence * 0.85, "UNKNOWN_DATE: treated as potentially stale"

    from datetime import date
    years_old = (date.fromisoformat(current_date) -
                 date.fromisoformat(source_date)).days / 365.25

    penalties = {
        "STABLE":   lambda y: 1.0,
        "SLOW":     lambda y: max(0.70, 1.0 - 0.01 * max(0, y - 5)),
        "MEDIUM":   lambda y: max(0.60, 1.0 - 0.033 * max(0, y - 3)),
        "FAST":     lambda y: max(0.50, 1.0 - 0.08 * max(0, y - 1)),
        "BREAKING": lambda y: max(0.40, 1.0 - 0.15 * max(0, y - 0.5)),
    }

    multiplier = penalties[decay_class](years_old)
    adjusted = base_confidence * multiplier
    note = f"{decay_class}: source {years_old:.1f} years old; penalty {(1-multiplier)*100:.0f}%"
    return adjusted, note
```

---

## Knowledge graph stale-fact detection

During ST-2 (knowledge graph check), run temporal layer on confirmed facts:

```python
def check_confirmed_facts_staleness(confirmed_facts: list, domain_class: str) -> list:
    """
    Returns list of confirmed facts that may be stale given current domain class.
    These are flagged as FLAG_FOR_RECONFIRMATION candidates before research begins.
    """
    decay_class = DOMAIN_DECAY_DEFAULTS.get(domain_class, "MEDIUM")
    stale = []
    for fact in confirmed_facts:
        _, note = apply_temporal_penalty(1.0, fact.get("date"), decay_class, today())
        if "penalty" in note and float(note.split("%")[0].split()[-1]) > 20:
            stale.append({**fact, "staleness_note": note})
    return stale
```

Stale confirmed facts are NOT automatically removed — they're flagged as uncertain
and the researcher is told not to treat them as established ground in this session.

---

## Synthesis output

Add to each section's confidence note:
```
Temporal sensitivity: FAST domain — sources beyond 2 years flagged.
N sources with unknown date treated as potentially stale.
Oldest cited source: [date]. Newest: [date].
```

Add to recommended queries when BREAKING or FAST decay class detected:
```
"[topic] latest developments 2025"  — recency_filter: "month"
```

---

## Feedback

Positive: stale-fact flagging catches a confirmed fact that has since been
          superseded by new evidence

Negative: temporal penalty is applied to a STABLE-class fact and reduces
          confidence unnecessarily → review domain classification or fact's
          decay class override
