# Synthesis Engine

Part of: the-quiet-council v3.2.1
Load when: writing the master report — Phase ST-8.

---

## Purpose

Thirteen researcher outputs plus a contradiction map becomes one research report.
Not a summary of summaries. An integrated analysis that acknowledges disagreement,
tracks confidence, names gaps honestly, and gives the reader what they need to
reach their own conclusions.

The synthesis is not a PR exercise for the majority view. It's a map of what
the evidence currently supports, what it disputes, and what it can't answer.

---

## Synthesis procedure

```
Step 1. Read all 13 outputs and the contradiction map.
Step 2. Identify 5–8 major themes across all outputs.
        A theme qualifies if 3 or more independent researchers raised it.
Step 3. Identify 2–4 outlier findings — things only 1–2 researchers surfaced.
        These are either blind spots in the majority or genuine weak signals.
        Note them separately; do not fold them into mainstream themes.
Step 4. Check: has the knowledge graph been updated (ST-7) before writing?
        If no: return to ST-7. Synthesis happens after graph is updated.
Step 4b. Load calibration_config from SessionData (set by ST-8a audience-calibrator).
        If not set: default to ANALYST persona, full structured report.
Step 5. Draft the executive summary (< 300 words).
        Use audience register from calibration_config.
        State what the research actually shows, with appropriate confidence.
        Use FINAL confidence (propagated, temporally adjusted) — not raw heuristic.
Step 6. Write each thematic section.
        Each section must:
          — State the main finding for that theme
          — Attribute to contributing researchers and cite their sources
          — Use propagated_confidence scores from SessionData, not heuristic_confidence
          — Note any contradictions from the map (including steelman outcomes)
          — Give a section confidence level in format calibration_config specifies
        Outlier findings get their own section: "What the majority missed."
Step 7. Write the Contrarian Brief as a standalone section.
        Never fold the contrarian into mainstream synthesis.
        If the Contrarian's findings are well-sourced, the confidence reflects that.
        Include steelman_outcomes for each direct contradiction raised.
        If the Contrarian found something the mainstream missed, say so plainly.
Step 8. Write the Gaps section (minimum 3 items):
          — What wasn't found and why it matters
          — What follow-up query would address it
          — Which researcher's lens is best positioned to pursue it
          — Carry forward any unresolved gaps from prior sessions (loaded at ST-1)
Step 9. Write Recommended Queries.
        Each query should be specific enough to drop into Perplexity directly.
        Source: NEEDS_MORE contradictions + explicit gaps + outlier threads.
        Include recency_filter recommendations for FAST/BREAKING decay topics.
Step 10. Compile Source Registry from SessionData.source_registry.
         Include temporal_penalty, propagation_penalty, final_confidence_weight per source.
Step 11. Build the Confidence Dashboard (one row per section).
         Show: base → after temporal → after propagation → final.
Step 12. Build the Spider Trail:
          — List key entities from this session as [[wikilinks]]
          — For each entity, list 3–5 related entities (also [[wikilinked]])
          — This gives agents a traversal map into the knowledge graph
Step 13. Generate wiki/{topic-slug}.md from wiki/_template.md.
         Populate from: executive summary, key entities (spider trail), confirmed facts
         (from SessionData.confirmed_facts added), active disputes, session entry.
         Store path in SessionData.wiki_page_generated.
```

---

## Confidence scoring

```
HIGH    — 3+ researchers, high-quality sources, no major contradictions
MEDIUM  — 2+ researchers, mixed quality, or 1–2 unresolved contradictions
LOW     — Single researcher, low-quality sources, or directly disputed
          by Contrarian with credible evidence

Overall session:
HIGH    — Majority of sections HIGH; Contrarian found only peripheral disputes
MEDIUM  — Mixed; some strong, some contested
LOW     — Significant portions disputed or unverifiable
```

---

## Report structure

```markdown
# The Quiet Council: Research Report
## {TOPIC}
**Session:** {session_id}
**Date:** {date}
**Depth:** {depth_level}
**Overall Confidence:** HIGH / MEDIUM / LOW
**Researchers:** 12 specialist agents + 1 contrarian

---

## Executive Summary
{< 300 words — the actual answer, plainly stated, with appropriate confidence}

---

## Thematic Findings

### {Theme 1} — Confidence: HIGH/MEDIUM/LOW
{Synthesis text with inline citations}
*Contributing researchers: {list}*
{Contradiction note if applicable — never omitted}

### {Theme 2}
...

### What the Majority May Have Missed
{Outlier findings from 1–2 researchers only — clearly flagged as such}

---

## The Contrarian Brief
*Researcher: The Contrarian*
*Confidence: HIGH/MEDIUM/LOW*

{Contrarian findings — unfiltered, not contextualised into softness}

**Direct contradictions raised:**
- [C001] vs {Researcher}, claim: "..."
- ...

---

## Contradiction Map
{Table from contradiction-engine.md — all types, all priorities}

---

## Gaps and Unknowns
1. **{Gap}** — why it matters; which lens would best pursue it
2. ...
3. ...

---

## Recommended Follow-Up Queries
1. "{Specific Perplexity query}" — targets Gap/Contradiction {ref}
2. ...

---

## Spider Trail
Key concepts from this session and their connections:

- [[{Entity 1}]] → related: [[{E2}]], [[{E3}]], [[{E4}]]
- [[{Entity 2}]] → related: [[{E1}]], [[{E5}]]
...

Full wiki: `wiki/entities.md` and `wiki/{topic-slug}.md`

---

## Source Registry
[SOURCE_1] (TIER_1) {URL}
[SOURCE_2] (TIER_2) {URL}
...
Total: {N} sources — {X}% TIER_1/2

---

## Confidence Dashboard
| Section | Confidence | Key caveats |
|---|---|---|
| {Theme 1} | HIGH | — |
| {Theme 2} | MEDIUM | Contradicted by Contrarian [C001] |
| Contrarian Brief | HIGH | — |
| Overall | MEDIUM | 2 unresolved disputes |

---

## Knowledge Graph Update
*Changes this session:*
- ADDED: [[{entity}]] to confirmed-facts.md
- DISPUTED: [[{entity}]] — see contradiction C002
- FLAGGED: [[{entity}]] — prior confirmed fact may be stale (TYPE_E)
```

---

## Writing rules

1. UK English. Contractions. This is for humans, not committees.
2. Vary sentence length. Long blocks of uniform prose are a sign something needs
   splitting up.
3. Every claim in the synthesis carries a citation. No unsourced assertions.
4. Do not hedge everything. Strong evidence gets stated strongly.
5. Do not overstate confidence because it reads better.
6. LOW confidence findings stay labelled LOW. Not elided. Not averaged upward.
7. The Contrarian section is not contextualised into softness.
   If they're right, the confidence says so. If they're partially right, say that.
8. The Spider Trail is not decorative. It's functional — formatted for agent
   traversal and wiki linking.
9. Route to `humanizer` skill before publishing if output is for external audiences.
