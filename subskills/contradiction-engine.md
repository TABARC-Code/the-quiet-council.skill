# Contradiction Engine

Part of: the-quiet-council v3.2.1
Load when: cross-checking researcher outputs — Phase ST-6.

---

## Purpose

Find genuine conflicts across 13 researcher outputs. Build a structured map.
Assign resolution status. Feed unresolved items into recommended_queries.
Update the knowledge graph's disputed-claims register.

This is not nuance detection. It's conflict detection. A "different perspective"
is not a contradiction. Two claims that cannot both be true at the same time —
that's a contradiction.

---

## Contradiction types

```
TYPE_A — Direct factual contradiction
          R2 says "studies show X increases Y"
          R8 says "meta-analysis shows X has no effect on Y"
          → Surface both, both citations, CRITICAL priority

TYPE_B — Definitional conflict
          R12 and R7 define the same term differently and draw
          incompatible conclusions from their own definitions
          → Surface the clash; route to R12 for conceptual resolution

TYPE_C — Framing conflict
          R3 frames an outcome as beneficial (net economic gain)
          R6 frames the same outcome as harmful (rights violation)
          → Note both framings; these may be irresolvable — say so explicitly

TYPE_D — Contrarian direct challenge
          The Contrarian targets a specific claim from researchers 1–12
          → Always surface; never smooth over; CONTRARIAN_CHALLENGE tag

TYPE_E — Cross-session conflict
          A claim from this session contradicts a CONFIRMED fact from a prior
          session in the knowledge graph
          → HIGH PRIORITY; investigate before synthesis; may indicate changing evidence
```

---

## Detection procedure

```
Step 1. Load all 13 researcher outputs.
Step 2. Extract factual claims from each output as discrete propositions.
        Start with quantitative claims (easiest to compare), then causal claims,
        then definitional claims.
Step 3. Build a claim matrix. For each claim, check if any other output contains
        a claim that contradicts it.
Step 4. Check all claims against knowledge-graph/confirmed-facts.md.
        Any disagreement with a confirmed fact = TYPE_E, CRITICAL.
Step 5. Categorise each conflict: TYPE_A, B, C, D, or E.
Step 6. Assign confidence delta:
          HIGH vs HIGH = critical; investigate before synthesis
          HIGH vs LOW = note and flag; the stronger source likely wins
          LOW vs LOW = flag but lower priority
Step 7. Assign resolution_status:
          CONFIRMED       — one side is clearly better-sourced; state which
          DISPUTED        — genuine expert disagreement, both credible
          DEFINITIONAL    — resolves if terms are defined the same way
          NEEDS_MORE      — insufficient evidence; feeds into recommended_queries
          TYPE_E_STALE    — prior confirmed fact may be outdated; re-research
Step 8. For any HIGH vs HIGH TYPE_A conflict:
          Trigger a follow-up query via sonar-api-layer.md before synthesis.
          Do not synthesise an unresolved critical factual conflict.
Step 9. Build the contradiction table.
Step 10. Update knowledge-graph/disputed-claims.md with all DISPUTED and
         NEEDS_MORE items. Remove any item that this session CONFIRMED.
```

---

## Contradiction table format

```yaml
contradictions:
  - id: C001
    type: TYPE_A
    priority: CRITICAL
    claim_a:
      researcher: "The Scientist"
      text: "..."
      citation: "[SOURCE_7]"
      confidence: high
    claim_b:
      researcher: "The Contrarian"
      text: "..."
      citation: "[SOURCE_31]"
      confidence: medium
    resolution_status: DISPUTED
    resolution_note: >
      Two meta-analyses conflict. R2's source is from 2019; Contrarian's from 2024.
      Temporal difference likely explains the gap — evidence has shifted.
    recommended_query: >
      "latest meta-analysis [X effect on Y] after 2022"
    knowledge_graph_action: UPDATE_DISPUTED

  - id: C002
    type: TYPE_E
    priority: CRITICAL
    claim_a:
      researcher: "The Historian"
      text: "..."
      citation: "[SOURCE_3]"
      confidence: high
    claim_b:
      source: "knowledge-graph/confirmed-facts.md"
      text: "..."
      session: "session-{YYYY-MM-DD}-NNN"
      confidence: high
    resolution_status: TYPE_E_STALE
    resolution_note: >
      Prior confirmed fact from session-{YYYY-MM-DD}-NNN may be outdated. New source
      postdates the prior session. Recommend re-confirming before synthesis.
    recommended_query: >
      "current status of [entity] as of 2025"
    knowledge_graph_action: FLAG_FOR_RECONFIRMATION
```

---

## Escalation rules

1. Any unresolved HIGH-vs-HIGH TYPE_A conflict triggers a follow-up researcher
   query before synthesis begins. Do not paper over it.
2. The Contrarian's challenges carry equal evidentiary weight to any researcher.
   They're not footnotes. If the Contrarian is better-sourced than the majority,
   say so in the map.
3. TYPE_E conflicts take precedence over all other synthesis work until they're
   resolved or explicitly deferred with a note.
4. If 3 or more TYPE_A DISPUTED conflicts cluster around the same subtopic:
   flag that subtopic as a KNOWLEDGE GAP CLUSTER in the synthesis, not just
   individual contradictions.

---

## Feedback

NEEDS_MORE → recommended_queries (every one, automatically)
DISPUTED → knowledge-graph/disputed-claims.md (every one)
CONFIRMED → knowledge-graph/confirmed-facts.md (remove from disputed if was there)
TYPE_E_STALE → session-log.md as a priority re-research item for the next session
