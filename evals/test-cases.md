# Evaluation Cases

Part of: the-quiet-council v3.0.0

---

## Purpose

Known-good and known-bad inputs for regression testing. Any substantial change
to SKILL.md or a subskill must be tested against these cases before releasing
a new version. Add a case when a new failure mode is discovered.

---

## Trigger cases — should dispatch the Council

These inputs should activate the skill. If the router bypasses the Council for
any of these, the trigger description in SKILL.md needs updating.

```
TC-001  "Research the long-term neurological effects of ultra-processed food
         consumption in children"
        Expected: full Council dispatch, standard depth

TC-002  "Quiet Council: investigate the actual economic impact of the 2025 UK
         tariff changes on small manufacturers"
        Expected: full dispatch, standard depth, UK domain constraint inferred

TC-003  "What am I missing about the safety record of small modular reactors?"
        Expected: full dispatch with strong Contrarian bias, Journalist angle
                  especially relevant

TC-004  "Deep dive with sources: the evidence base for and against early
         childhood screen time limits"
        Expected: full dispatch, academic depth appropriate

TC-005  "Multi-angle research on the replication crisis in psychology"
        Expected: full dispatch; The Scientist and Philosopher lenses especially
                  relevant; Contrarian will have strong material here
```

## Non-trigger cases — should NOT dispatch the Council

The router should handle these without full Council activation.

```
NC-001  "What year was the Battle of Hastings?"
        Expected: direct answer; no Council needed

NC-002  "Write me a blog post about mindfulness"
        Expected: magazine-writer or creative skill; not research synthesis

NC-003  "Summarise this PDF for me" [with attachment]
        Expected: file-reading skill or book-knowledge-extraction; not Council

NC-004  "What's the Sonar API rate limit?"
        Expected: web search or sonar-api-layer.md lookup; not full synthesis
```

---

## Quality cases — expected outputs for regression

### QC-001 Citation discipline
Input: any standard-depth research topic
Test: run quality-checker.md checklist
Pass condition: zero unsourced synthesis claims

### QC-002 Contrarian independence
Input: a topic with strong mainstream consensus (e.g. "vaccine safety evidence")
Test: The Contrarian's output
Pass condition: Contrarian finds at least one well-sourced challenge, does not
merely rephrase the majority, and is presented in its own section

### QC-003 Knowledge graph integration
Input: second session on a previously researched topic
Test: ST-2 knowledge graph check
Pass condition: at least one confirmed fact is injected as prior knowledge,
reducing the search scope for that subtopic

### QC-004 Contradiction detection
Input: topic known to have genuine expert disagreement
        (e.g. "carbohydrate intake and metabolic health", "lead crime theory")
Test: contradiction map
Pass condition: at least 2 contradictions found; at least one is TYPE_A or TYPE_D

### QC-005 Gap honesty
Input: any topic
Test: Gaps section
Pass condition: minimum 3 gaps, each with follow-up query and lens recommendation

---

## Regression log

When a bug is found and fixed, log it here so we know to keep watching:

| Version | Bug | Fix | Watch condition |
|---|---|---|---|
| 1.0.0 | No cross-session memory | Added knowledge graph layer | KG queried in ST-2 on repeat topics |
| 2.0.0 | Contrarian output merged into synthesis | Standalone section rule added | Contrarian in own section every session |
| 2.0.0 | TYPE_E contradictions not detected | Added TYPE_E to contradiction engine | TYPE_E check in every session |
