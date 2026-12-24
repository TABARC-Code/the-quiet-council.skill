# Quality Checker

Part of: the-quiet-council v3.2.1
Load when: Phase ST-10 self-evaluation, after synthesis is complete.
New in: v2.0.0 — updated v3.0.0 (Kaizen pass 5)

---

## Purpose

The Council evaluates its own output before it's handed to the user. Not just
checking for bugs — checking for epistemological failure. The system that
can't evaluate itself can't improve.

---

## Quality checklist

Run after synthesis. All items must be checked. Failures are logged in session-log.md
and may trigger a targeted Kaizen flag.

### Citation discipline (every item must pass)
- [ ] Every claim in the synthesis has a citation tag
- [ ] No citation tag is used in the synthesis without appearing in the source registry
- [ ] All researchers returned >= 3 citations. If any returned < 3 → log `LOW_CITATION_RESEARCHER`
- [ ] No TIER_4 sources are the sole support for a HIGH-confidence claim

### Contrarian discipline
- [ ] The Contrarian Brief is a standalone section — not folded into mainstream
- [ ] The Contrarian's confidence is scored independently on source quality, not suppressed
- [ ] If the Contrarian agreed with the majority on every point → log `CONTRARIAN_FAILED_BRIEF`
      (this is a quality failure in the brief, not a success of the majority)

### Contradiction map completeness
- [ ] At least one contradiction identified per session (if zero, either the topic is
      genuinely settled — note this — or the detection missed something)
- [ ] All HIGH-priority TYPE_A conflicts are either CONFIRMED, DISPUTED, or triggered
      a follow-up query — none are left in limbo
- [ ] All TYPE_E cross-session conflicts were investigated before synthesis

### Gap honesty
- [ ] Minimum 3 gaps in the Gaps section
- [ ] Each gap has: (a) why it matters, (b) which lens would pursue it, (c) a follow-up query
- [ ] No gap is "we couldn't find anything" — that's not a gap, it's an absent search

### Knowledge graph integrity
- [ ] All confirmed findings from this session are written to confirmed-facts.md
- [ ] All DISPUTED findings are written to disputed-claims.md
- [ ] All new [[wikilinks]] from the spider trail appear in entities.md
- [ ] No entity appears in the spider trail that wasn't mentioned in a researcher output

### Executive summary
- [ ] < 300 words
- [ ] States the actual answer, not just "it's complicated"
- [ ] Confidence is explicit — not implied

### Cross-session integrity
- [ ] Prior session data was checked in ST-2 before searching
- [ ] Any TYPE_E conflicts are logged in session-log.md for next session

---

## Metrics logging

Write to `evals/session-log.md` after every session:

```yaml
session:
  id: "{session_id}"
  date: "{date}"
  topic: "{topic}"
  depth_level: "{level}"

quality_metrics:
  researchers_completed: N        # of 13
  researchers_unavailable: []     # names of failed agents
  total_sources: N
  tier_1_2_percentage: 0.XX
  convergent_sources: N
  contradictions_found: N
  contradictions_resolved: N
  gaps_logged: N
  contrarian_failed_brief: false
  low_citation_researchers: []

kaizen_flags:
  - type: "LOW_CITATION_RESEARCHER"
    researcher: "The Futurist"
    citations_returned: 2
    action: "Review Futurist system prompt for this topic class"
  - type: "CONTRARIAN_FAILED_BRIEF"
    action: "Raise contrarian temperature or tighten adversarial brief"

knowledge_graph_changes:
  confirmed_facts_added: N
  disputed_claims_added: N
  disputed_claims_resolved: N
  entities_added: N
  type_e_conflicts: N

session_notes: >
  Free-text observations about this session's quality. What worked. What didn't.
  What the next session on this topic should prioritise.
```

---

## Kaizen flag conditions

Log a flag when:

| Flag | Condition | Suggested action |
|---|---|---|
| `LOW_CITATION_RESEARCHER` | Any agent returns < 3 citations | Tighten that agent's system prompt |
| `CONTRARIAN_FAILED_BRIEF` | Contrarian agrees with majority on every point | Raise temperature; sharpen adversarial brief |
| `ZERO_CONTRADICTIONS` | No contradictions found | Either topic is settled (note it) or detection missed something |
| `HIGH_TIER4_RATIO` | TIER_4 sources > 15% | Domain may lack quality sources; note explicitly |
| `UNSOURCED_SYNTHESIS_CLAIM` | Synthesis claim without citation | synthesis-engine.md defect; fix and re-run |
| `TYPE_E_NOT_INVESTIGATED` | Cross-session conflict not resolved before synthesis | Process defect; update ST-6 procedure |
| `KG_NOT_QUERIED` | Knowledge graph check skipped | ST-2 defect; check session-log for pattern |
| `GAP_SECTION_TOO_SHALLOW` | Gaps section < 3 items or lacks follow-up queries | Insufficient gap analysis |

Any flag triggers a note in the README's Kaizen log at the next skill update.
Three flags of the same type in consecutive sessions triggers a mandatory
targeted improvement pass on the affected subskill.

---

## Evals

See `evals/` directory for evaluation cases.

`evals/quality-checklist.md` — this file's checklist in standalone form
`evals/session-log.md` — running session metrics
`evals/test-cases.md` — known good and known bad inputs for regression testing
