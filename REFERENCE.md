# The Quiet Council — Reference

Part of: the-quiet-council v3.2.1
Load when: you need the full Kaizen history or verbose ecosystem contract details.
Not loaded on every session — keep SKILL.md lean.

---

## Kaizen Log

| Pass | Version | Changes | Defect class closed |
|---|---|---|---|
| 0 | 1.0.0 | Initial build (perplexity-research-council) | — |
| 1 | 2.0.0 | Rename; Knowledge Graph; wiki trail; cross-session memory; ST-10 self-eval | No cross-session learning |
| 2 | 2.0.0 | WideSeek width-scaling; isolated context model; async dispatch | Context pollution |
| 3 | 2.0.0 | Token discipline; wiki hierarchy rule | Token overhead |
| 4 | 2.0.0 | Bidirectional info flow; TYPE_E contradictions; feedback loops | One-pass failure |
| 5 | 2.0.0 | quality-checker.md; evals; convergent source flagging; humanizer link | No self-evaluation |
| 6 | 3.0.0 | Steelman engine (ST-6b) | Contrarian winning by default |
| 7 | 3.0.0 | Domain router (ST-3b) | Generic lenses underperform on specialist domains |
| 8 | 3.0.0 | Temporal sensitivity layer (ST-5b) | All sources treated as equally current |
| 9 | 3.0.0 | Confidence propagation (ST-5c) | Citation laundering inflating confidence |
| 10 | 3.0.0 | Audience calibration (ST-8a) | One-size synthesis regardless of reader |
| 11 | 3.1.0 | Command-line port; scripts/ directory; real async Python dispatch; persistent KG on filesystem | Skill was chat-only; KG was spec not reality |
| 12 | 3.2.0 | Audit of the scripts against their own specs; kg_read.py; tests/ | Scripts that passed by inspection and failed on contact (below) |

### Pass 12 — defects found and closed

| Script | Defect | Effect |
|---|---|---|
| kg_write.py | `write_disputed_claim` joined its heading and body with a conditional expression, so the body only existed when the heading was already there | The first dispute under any topic was written as a bare heading. Every new topic lost its first dispute |
| kg_write.py | Section check was a substring test | A topic called `tea` believed `## tea-temperature` was its own section |
| temporal.py | Penalty was recovered by regex from the note text; the unknown-date note reads "(15% penalty)", the regex wanted "penalty 15%" | Sources with no date got zero penalty, exactly the ones the spec says to distrust. Undated KG facts never went stale |
| domain.py | Keywords matched as substrings of the whole topic | "maintain" scored as AI, "lawn" as law. Returned config dicts were shared, so a caller editing one edited every later result |
| normalise.py | Tier matched anywhere in the URL, so `wix.com` was TIER_4 (contains `x.com`), `notnature.com` TIER_1 and `?u=nature.com` TIER_1 | Authority tags could be gamed by a look-alike host or a query string |
| normalise.py | Tracking filter dropped any param starting `ref` or `source`, and the whole URL was lower-cased | Real parameters lost, case-sensitive paths merged into the wrong page |
| session.py | `--ack` was checked in `sys.argv` but never declared to argparse | Academic depth could not be acknowledged from the command line at all |
| dispatch.py, session.py, run_council.py | Three copies of the model map, one with a `perplexity/` prefix and two without | Different scripts could send different model strings for the same depth |
| run_council.py | ST-2 only printed that a facts file existed; wiki template path was built from the wiki directory's parent | Prior knowledge never reached the researchers; a custom `--wiki-dir` found no template |

Not verified in this pass: Perplexity's current model names, parameters and prices. Their docs pages could not be read in full when this was written. Treat `COST_ESTIMATES` and `MODEL_MAP` as working assumptions and check them before relying on a cost figure.

---

## Ecosystem Contracts (verbose)

### SENDS_TO

**book-knowledge-extraction**
What we send: full synthesis report + source registry + spider trail [[wikilinks]].
What they do: treat synthesis as a structured source; extract confirmed claims; map
spider trail entities into their relationship graph.
book-knowledge-extraction must declare `RECEIVES_FROM: the-quiet-council`.

**spider-web-analyst**
What we send: contradiction map + gap list.
What they do: system-pressure analysis; hidden incentive mapping; leverage points.
spider-web-analyst must declare `RECEIVES_FROM: the-quiet-council`.

**llm-white-paper-strategist**
What we send: full synthesis + source registry + confidence dashboard.
What they do: use as primary evidence base; contradiction map → risk/contested section;
LOW confidence findings surface explicitly, not papered over.
llm-white-paper-strategist must declare `RECEIVES_FROM: the-quiet-council`.

**magazine-writer**
What we send: synthesis + per-researcher angle findings + contrarian brief + spider trail.
What they do: re-angle and re-draft (not reformat); the evidence is ours; the storytelling is theirs.
magazine-writer must declare `RECEIVES_FROM: the-quiet-council`.

**humanizer**
What we send: final report text, pre-publication.
What they do: remove AI register; structure and citations preserved.
Route only when output is for external audiences.
humanizer must declare `RECEIVES_FROM: the-quiet-council`.

### RECEIVES_FROM

**skill-builder**
They send: audit results, Kaizen patches, version bumps.
We expect: SKILL.md updates and changelog entries.

**router**
They send: topic string + depth level + domain constraints.
We expect: initialise SessionData and proceed from ST-1.

**book-knowledge-extraction**
They send: structured extracts from source materials.
We receive: high-quality knowledge blocks → inject into knowledge graph.
Creates a reinforcing loop: Council researches → extraction → graph grows →
next session starts ahead.

---

## Feedback Loop Conditions

### Positive signals (reinforce)
- KG reduces redundant queries by > 20% on repeat topics
- Contrarian surfaces a finding later confirmed as the key insight
- Source registry > 60% TIER_1/2
- User rates report actionable without requesting clarification
- `scripts/run_council.py` completes without kg_write_failures

### Negative signals (Kaizen flag)
- Any researcher returns < 3 citations → LOW_CITATION_RESEARCHER
- Contrarian agrees with majority on every point → CONTRARIAN_FAILED_BRIEF
- Zero contradictions on a non-trivial topic → ZERO_CONTRADICTIONS
- TIER_4 sources > 15% → HIGH_TIER4_RATIO
- Synthesis contains an unsourced claim → UNSOURCED_SYNTHESIS_CLAIM
- TYPE_E conflict not investigated before synthesis → TYPE_E_NOT_INVESTIGATED
- Knowledge graph not queried at ST-2 → KG_NOT_QUERIED
- Gap section < 3 items → GAP_SECTION_TOO_SHALLOW
- Script execution failed → SCRIPT_FAILURE

Three consecutive flags of the same type → mandatory improvement pass on the
affected sub-skill or script.

---

## Architecture References

**WideSeek-R1** (Xu et al., Feb 2026) — width-scaling principle: as tasks expand
in breadth, the bottleneck shifts from individual competence to organisational
capability. 4B model in parallel matches 671B single-agent via width.

**Karpathy LLM Wiki** — Obsidian-compatible [[wikilinks]] as a traversable
knowledge graph for LLM agents. No database. Plain markdown with discipline.

**Perplexity Skills design principle** — every sentence in a skill has a token
cost paid on every session. Sub-skills load on demand. Nothing loads that isn't
needed for the current phase.
