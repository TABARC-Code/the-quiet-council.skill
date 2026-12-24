# Confidence Propagation

Part of: the-quiet-council v3.2.1
Load when: Phase ST-5c — after temporal layer, before contradiction mapping.
New in: v3.0.0 (Kaizen pass 9)

---

## Purpose

Citation laundering is a real thing. Source A makes a claim. Source B cites Source A.
Source C cites Source B. The Council's researcher finds Source C. The confidence
presented to the synthesis reflects Source C — but the actual evidentiary chain
traces back through three links to one original claim that may have been preliminary,
contested, or simply wrong.

Each hop through a citation chain should degrade confidence. Not catastrophically —
legitimate secondary literature synthesises and reviews — but measurably. A claim
that rests on a chain of tertiary citations is not as well-evidenced as a claim
backed by three independent primary sources.

This layer detects citation depth, degrades confidence accordingly, and flags
citation-chain findings explicitly in the synthesis.

---

## Citation depth classes

```
PRIMARY       — Direct empirical work: experiment, field study, original dataset,
                primary court ruling, official statistics.
                No penalty. This is ground truth.

SECONDARY     — Literature review, meta-analysis, systematic review, summary of
                primary sources. Some interpretation; slight distance from evidence.
                Penalty: 0.05 (5% confidence reduction)

TERTIARY      — News report citing a study, blog citing a paper, overview article
                citing secondary literature, Wikipedia (even if accurate).
                Penalty: 0.12 (12% confidence reduction)

QUATERNARY+   — Citation of a citation of a citation. Source cites a news article
                that cited a study. "As reported by [outlet] which cited [paper]."
                Penalty: 0.22 (22% confidence reduction)
                Automatic flag: CITATION_CHAIN_DEEP in synthesis
```

---

## Detection

Citation depth detection is heuristic — Sonar doesn't return citation depth metadata.
Classify using source type and URL signals:

```python
def classify_citation_depth(url: str, tier: str) -> str:
    """
    Heuristic classification. Errs towards deeper when uncertain.
    """
    # TIER_1 sources (arxiv, pubmed, .gov, .ac.uk) are usually PRIMARY or SECONDARY
    if tier == "TIER_1":
        # Meta-analyses and systematic reviews are SECONDARY
        if any(k in url.lower() for k in ["review", "meta", "systematic", "cochrane"]):
            return "SECONDARY"
        return "PRIMARY"

    # TIER_2 (major press) are almost always TERTIARY
    if tier == "TIER_2":
        return "TERTIARY"

    # Everything else is TERTIARY or worse
    return "TERTIARY"
```

When a researcher's query is specifically targeted at primary sources
(The Scientist at standard depth or higher), assume PRIMARY unless the
URL signals otherwise.

When a researcher's query is general (The Journalist, The Futurist), assume
SECONDARY at best; TERTIARY for most news and summary sources.

---

## Propagation calculation

```python
def propagate_confidence(
    base_confidence: float,
    citation_depths: list[str]     # depth class per cited source
) -> tuple[float, str]:
    """
    Average penalty across all citations for this finding.
    Returns (adjusted_confidence, propagation_note)
    """
    depth_penalties = {
        "PRIMARY":      0.00,
        "SECONDARY":    0.05,
        "TERTIARY":     0.12,
        "QUATERNARY+":  0.22
    }

    if not citation_depths:
        return base_confidence * 0.80, "NO_CITATIONS: confidence reduced"

    avg_penalty = sum(depth_penalties.get(d, 0.12) for d in citation_depths) / len(citation_depths)
    adjusted = max(0.20, base_confidence * (1 - avg_penalty))

    dominant = max(set(citation_depths), key=citation_depths.count)
    note = f"Citation depth: {dominant} dominant (avg penalty {avg_penalty*100:.0f}%)"

    if "QUATERNARY+" in citation_depths:
        note += " — CITATION_CHAIN_DEEP flag"

    return adjusted, note
```

---

## Synthesis output

Each finding in the synthesis gets a propagation note in its confidence line:

```
Confidence: MEDIUM (0.65 — adjusted from 0.75; tertiary citation chain detected)
```

The confidence dashboard aggregates propagation impacts per section:

```
| Section | Base confidence | After temporal | After propagation | Final |
|---|---|---|---|---|
| Theme 1 | HIGH (0.85) | 0.82 | 0.76 | MEDIUM-HIGH |
```

---

## SessionData write-back

After all propagation calculations are complete, write results to SessionData:

```python
def write_propagation_to_session(session: SessionData,
                                  researcher_results: list[dict]) -> None:
    """
    Write propagated_confidence back to SessionData.researcher_outputs[].
    Also update SessionData.source_registry entries with propagation_penalty.
    Called at end of ST-5c before contradiction mapping begins.
    """
    for result in researcher_results:
        researcher_name = result["researcher"]
        # Find matching entry in session.researcher_outputs
        for output in session.researcher_outputs:
            if output.researcher == researcher_name:
                output.propagated_confidence = result["propagated_confidence"]
                output.temporal_note = result.get("temporal_note", "")
                break

    # Update source registry entries with propagation penalty
    for source_entry in session.source_registry:
        source_id = source_entry.id
        if source_id in result.get("source_penalties", {}):
            source_entry.propagation_penalty = result["source_penalties"][source_id]
            source_entry.final_confidence_weight = (
                (1.0 - source_entry.temporal_penalty) *
                (1.0 - source_entry.propagation_penalty)
            )

    session.propagation_applied = True

    # Log any CITATION_CHAIN_DEEP flags
    for result in researcher_results:
        for flag in result.get("citation_chain_deep_flags", []):
            if flag not in session.citation_chain_deep_flags:
                session.citation_chain_deep_flags.append(flag)
```

---

## What this prevents

The standard failure case: a finding cited from a news article (TERTIARY) that
cited a press release (not even a paper) gets presented in the synthesis at the
same confidence as a finding backed by a meta-analysis of 50 RCTs. The propagation
layer makes that difference visible and quantified.

---

## Feedback

Positive: CITATION_CHAIN_DEEP flag correctly predicts that a finding was later
          revised or retracted when the primary source was examined

Negative: PRIMARY classification assigned to a source that is actually a review
          (inflates confidence) → review domain-specific classification heuristics
