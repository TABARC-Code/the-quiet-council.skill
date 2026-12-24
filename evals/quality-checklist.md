# Quality Checklist

Part of: the-quiet-council v3.0.0
Standalone form of the checklist in subskills/quality-checker.md.
Load at ST-10. Run in order. Every item must be checked. Log failures.

---

## BLOCK A — Citation discipline

- [ ] A1. Every claim in the synthesis has a `[SOURCE_N]` citation tag
- [ ] A2. No `[SOURCE_N]` tag appears in synthesis without an entry in the source registry
- [ ] A3. Every researcher returned ≥ 3 citations
      → If any returned < 3: log `LOW_CITATION_RESEARCHER` with researcher name
- [ ] A4. No TIER_4 source is the sole support for any HIGH-confidence claim
- [ ] A5. Convergent sources (found by 3+ agents) are flagged in the source registry
- [ ] A6. Temporal penalties have been applied per `subskills/temporal-layer.md`
- [ ] A7. Confidence propagation has been applied per `subskills/confidence-propagation.md`
- [ ] A8. No CITATION_CHAIN_DEEP flag is silently swallowed — all appear in confidence dashboard

---

## BLOCK B — Contrarian discipline

- [ ] B1. The Contrarian Brief is a standalone section — not folded into mainstream synthesis
- [ ] B2. The Contrarian's confidence is scored on source quality, independently
- [ ] B3. Every TYPE_D contradiction has a steelman note from `subskills/steelman-engine.md`
- [ ] B4. Steelman outcomes (SURVIVES / WEAKENED / DEFEATED) are reflected in contradiction map priorities
- [ ] B5. If Contrarian agreed with majority on every point → log `CONTRARIAN_FAILED_BRIEF`
      This is a brief quality failure, not a majority vindication.

---

## BLOCK C — Contradiction map completeness

- [ ] C1. At least one contradiction identified. If zero: either topic is genuinely settled
      (note this explicitly) or detection missed something (flag `ZERO_CONTRADICTIONS`)
- [ ] C2. All HIGH-priority TYPE_A conflicts are CONFIRMED, DISPUTED, or triggered a follow-up query
- [ ] C3. All TYPE_D contradictions have steelman notes
- [ ] C4. All TYPE_E cross-session conflicts were investigated before synthesis began
- [ ] C5. All NEEDS_MORE items appear in recommended_queries

---

## BLOCK D — Gap honesty

- [ ] D1. Minimum 3 gaps in the Gaps and Unknowns section
- [ ] D2. Each gap states: (a) what wasn't found, (b) why it matters, (c) which lens pursues it, (d) a concrete follow-up query
- [ ] D3. No gap is "we couldn't find anything" without specifying what was searched and why it failed
- [ ] D4. Gaps from prior session open gaps (loaded in ST-1) are addressed or re-noted

---

## BLOCK E — Knowledge graph integrity

- [ ] E1. All facts confirmed by 3+ researchers this session are written to `confirmed-facts.md`
- [ ] E2. All DISPUTED findings are written to `disputed-claims.md`
- [ ] E3. All new [[wikilinks]] from the spider trail appear in `wiki/entities.md`
- [ ] E4. No entity appears in spider trail that wasn't mentioned in a researcher output
- [ ] E5. `topic-index.md` has been updated with this session's entry
- [ ] E6. `wiki/{topic-slug}.md` has been generated from the `wiki/_template.md`
- [ ] E7. Any TYPE_E stale-fact flags are written to `knowledge-graph/confirmed-facts.md`
      under the FLAG_FOR_RECONFIRMATION status — not deleted

---

## BLOCK F — Executive summary

- [ ] F1. Under 300 words
- [ ] F2. States the actual answer — not "it's complicated" without resolution
- [ ] F3. Confidence level is explicit (HIGH / MEDIUM / LOW), not implied
- [ ] F4. Calibrated for declared audience persona (from `subskills/audience-calibrator.md`)

---

## BLOCK G — Session data handling

- [ ] G1. `session_id` generated in format `session-YYYY-MM-DD-NNN` before ST-4 dispatch
- [ ] G2. Session data object (`SessionData`) written to `evals/session-log.md` at ST-10
- [ ] G3. If any KG write failed mid-session: failure logged; partial writes do not corrupt
      existing entries; failed writes flagged in session notes
- [ ] G4. Prior session data was loaded at ST-1 (not skipped)
- [ ] G5. ST-2 knowledge graph check ran before first Sonar call fired

---

## BLOCK H — Domain and audience calibration

- [ ] H1. Domain class detected in ST-3b and passed to researcher prompts
- [ ] H2. Researcher weight adjustments from domain-router applied before dispatch
- [ ] H3. Audience persona detected or asked for in ST-8a before synthesis began
- [ ] H4. Synthesis register matches declared audience persona

---

## BLOCK I — Cost and resource

- [ ] I1. If `depth_level = academic`: cost warning was surfaced and `cost_warning_ack = true`
      before dispatch. If not acknowledged: session halted at ST-3.
- [ ] I2. Total tokens used logged in session data
- [ ] I3. Any UNAVAILABLE researchers named explicitly in Gaps section

---

## Result logging

After completing all blocks, write result to `evals/session-log.md`:

```yaml
checklist_pass: true | false
failed_items:   []          # list any item IDs that failed (e.g. A3, B5, C1)
kaizen_flags:   []          # flags triggered by failures
```

Any failure in BLOCK A, B, or C is a CRITICAL quality failure.
Any failure in BLOCK G is a DATA INTEGRITY failure.
Both require a session note and Kaizen flag.
