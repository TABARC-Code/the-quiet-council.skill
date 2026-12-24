---
name: the-quiet-council
description: >
  Multi-angle deep research orchestrator. Twelve specialist researcher personas attack any
  topic from distinct analytical lenses via the Perplexity Sonar API. One contrarian works
  the inversion. A Knowledge Graph grows from session to session so the Council learns
  what it already knows. Outputs a structured report with citations, confidence scores,
  contradiction maps, and a live wiki trail agents can follow like thread on a web.
  Use when: "research this deeply", "investigate from all angles", "quiet council",
  "give me the full picture", "what am I missing about X", "multi-angle research",
  "contrarian view on", "deep dive with sources", "comprehensive research report",
  or any topic where a single search pass clearly won't be enough. Width research
  over depth — 13 minds working in parallel beats one mind working for longer.
metadata:
  author: TABARC-Code
  author_url: https://github.com/TABARC-Code/
  version: 3.2.1
  dewey_decimal_code: '025.524'
  classification_label: Information retrieval, multi-agent synthesis, and knowledge graph systems
  api_dependency: Perplexity Sonar API (sonar / sonar-pro / sonar-deep-research)
  prior_name: perplexity-research-council
  kaizen_pass: 12
  linked_skills:
    SENDS_TO:
      - book-knowledge-extraction
      - spider-web-analyst
      - llm-white-paper-strategist
      - magazine-writer
      - humanizer
    RECEIVES_FROM:
      - skill-builder
      - router
      - book-knowledge-extraction
---

# The Quiet Council

*Because the best researchers don't shout.*

Author: TABARC-Code
Repository: https://github.com/TABARC-Code/

---

## What this is

Twelve people walk into a room. A thirteenth sits in the corner making pointed notes.
You give them all the same topic. They search independently — via Perplexity Sonar —
each constrained to their own analytical lens, their own temperature, their own brief.
They come back. The Council synthesises. The contrarian dismantles it.

The output isn't a polished answer. It's a research report with: cited findings from
thirteen independent angles, a contradiction map, a knowledge graph update, a wiki
trail of linked concepts agents can traverse, explicit gaps, confidence scores, and
follow-up query suggestions. You get the whole picture — including the uncomfortable
bits the mainstream researchers structurally can't see.

This is width research, not depth. Thirteen minds in parallel. The architecture
comes from WideSeek-R1's width-scaling theorem: as tasks expand in breadth, the
bottleneck shifts from individual competence to organisational capability.

---

## Sequential Thinking Procedure

Execute in order. Do not skip. Do not collapse phases. Number every step.

```
ST-1  INTAKE
      Parse: topic, depth_level, domain_constraints, excluded_angles, output_format
      Check: any prior session data in knowledge-graph/session-log.md
      If prior sessions exist → load prior contradiction threads and open gaps
      If no prior: initialise fresh session log

ST-2  KNOWLEDGE GRAPH CHECK
      Load: knowledge-graph/topic-index.md (if exists)
      Scan for [[wikilinks]] matching this topic or close synonyms
      Identify: what the Council already knows, what's confirmed, what's disputed
      Reduce redundant searching: skip subqueries the graph already has covered at HIGH confidence
      Script: scripts/kg_read.py parses confirmed-facts.md, picks the facts that share words with the
      topic and passes them to ST-3 as prior knowledge. Facts past their decay threshold are flagged
      FLAG_FOR_RECONFIRMATION instead of being trusted.

ST-3  DECOMPOSITION
      Break topic into 12 researcher angles (Researcher Registry)
      Generate the contrarian inversion of the topic
      Write search queries per angle (see researcher-prompt-library.md)
      If domain_constraints set → bake into every query

ST-3b DOMAIN ROUTING (subskills/domain-router.md)
      Detect domain class from topic and domain_constraints
      Apply researcher weight adjustments and temperature overrides
      Inject domain-specific prompt addenda into each researcher's system prompt
      Write domain_class to SessionData for use in ST-5b and ST-8a

ST-4  DISPATCH
      Fire all 13 agents via Sonar API (see sonar-api-layer.md)
      Model selection: depth_level → model matrix
      Each agent: isolated context, bespoke system prompt (with domain addenda), own temperature
      Contrarian: always sonar-deep-research, temperature 0.7, adversarial brief
      Collect: findings, citations, heuristic_confidence per researcher
      Write raw results to SessionData.researcher_outputs[]

ST-5  CITATION HARVEST
      Normalise all citations → global [SOURCE_N] registry (citation-normaliser.md)
      Apply TIER_1–TIER_4 quality tags
      Flag convergent sources (found by 3+ researchers independently) — strong signal
      Write source_registry and researcher_maps to SessionData

ST-5b TEMPORAL SENSITIVITY (subskills/temporal-layer.md)
      Apply decay class per domain_class from ST-3b
      Extract or estimate publication date for every source
      Calculate temporal confidence penalty per source
      Flag BREAKING/FAST domain facts with recency_filter recommendation
      Run staleness check on any confirmed facts loaded from KG in ST-2
      Write temporal_penalties to SessionData.source_registry entries

ST-5c CONFIDENCE PROPAGATION (subskills/confidence-propagation.md)
      Classify citation depth (PRIMARY / SECONDARY / TERTIARY / QUATERNARY+) per source
      Apply propagation penalty per researcher finding
      Flag CITATION_CHAIN_DEEP where QUATERNARY+ sources are present
      Write propagated_confidence to SessionData.researcher_outputs[]

ST-6  CONTRADICTION MAP
      Cross-check all 13 outputs (contradiction-engine.md)
      Types: A=factual, B=definitional, C=framing, D=contrarian challenge, E=cross-session
      Assign: CONFIRMED / DISPUTED / DEFINITIONAL / NEEDS_MORE / TYPE_E_STALE
      NEEDS_MORE → automatic entry in recommended_queries
      HIGH vs HIGH TYPE_A → trigger follow-up query via sonar-api-layer.md before proceeding

ST-6b STEELMAN ENGINE (subskills/steelman-engine.md)
      For every TYPE_D contradiction and all HIGH vs HIGH TYPE_A conflicts:
        Build best-case defence of the challenged claim
        Test Contrarian's evidence against the steelman version
        Assign: SURVIVES / WEAKENED / DEFEATED
        Adjust contradiction priority accordingly
      Write steelman_results to SessionData.contradiction_map[]

ST-7  KNOWLEDGE GRAPH UPDATE
      New entities → wiki/entities.md as [[wikilinks]]
      New confirmed facts → knowledge-graph/confirmed-facts.md
      New disputes → knowledge-graph/disputed-claims.md
      Update topic-index.md with this session's findings
      Maintain spider-trail: each new entity links to related entities via [[links]]

ST-8a AUDIENCE CALIBRATION (subskills/audience-calibrator.md)
      Detect or ask for audience persona (ANALYST / JOURNALIST / POLICY_MAKER /
        TECHNICAL_SPECIALIST / GENERAL_PUBLIC)
      Build calibration_config and pass to ST-8 synthesis-engine
      If persona = JOURNALIST: set route_after_output = "magazine-writer" in SessionData
      Write audience_persona and calibration_config to SessionData

ST-8  SYNTHESIS
      Load calibration_config from SessionData (set by ST-8a — must have run first)
      Write the master report (synthesis-engine.md)
      Every claim: source tag + researcher attribution
      Use propagated_confidence scores from SessionData, not raw heuristic_confidence
      Confidence per section reflects temporal and propagation adjustments
      Contrarian brief: separate, unfiltered, not softened
      Steelman outcomes reflected in contradiction section priorities
      Executive summary: the actual answer, < 300 words, audience-calibrated
      Generate wiki/{topic-slug}.md from wiki/_template.md
      Write synthesis_completed = True to SessionData

ST-9  OUTPUT
      Produce report in requested format
      Attach: source registry, confidence dashboard, gap list, recommended queries
      Attach: knowledge graph diff (what changed this session)
      Attach: spider trail (linked wiki concepts for agent traversal)

ST-10 SELF-EVALUATION
      Run quality checklist (evals/quality-checklist.md)
      Log session metrics to evals/session-log.md
      Trigger Kaizen flag if any negative signal fires
      Route outputs to downstream skills if applicable (see Ecosystem Contracts)
```

---

## The Researcher Registry

Thirteen agents. Thirteen lenses. One topic.

| # | Name | Lens | Temperature | Typical output |
|---|---|---|---|---|
| 1 | The Historian | Chronological context, precedent, origin | 0.25 | Timelines, causal chains |
| 2 | The Scientist | Empirical evidence, peer review, data | 0.20 | Studies, stats, methodology |
| 3 | The Economist | Markets, incentives, cost-benefit | 0.30 | Numbers, dynamics |
| 4 | The Sociologist | Social structures, culture, groups | 0.35 | Patterns, tensions |
| 5 | The Technologist | Systems, mechanisms, implementation | 0.30 | Architecture, capabilities |
| 6 | The Ethicist | Moral frameworks, harm, fairness | 0.40 | Arguments, dilemmas |
| 7 | The Lawyer | Regulatory landscape, precedent, risk | 0.20 | Statutes, rulings |
| 8 | The Psychologist | Cognition, motivation, behaviour | 0.30 | Studies, biases |
| 9 | The Journalist | Public record, narrative, power | 0.50 | Sources, suppression |
| 10 | The Futurist | Trends, forecasts, second-order effects | 0.50 | Scenarios, extrapolations |
| 11 | The Practitioner | Ground-level reality, friction | 0.40 | Case studies, failure modes |
| 12 | The Philosopher | Foundational assumptions, epistemology | 0.35 | Conceptual analysis |
| C | The Contrarian | Inversion, devil's advocate, what everyone missed | 0.70 | Direct contradictions |

Prompts for each agent live in `subskills/researcher-prompt-library.md`.

---

## Depth Levels

| depth_level | Researcher model | Contrarian model | Use when |
|---|---|---|---|
| `quick` | sonar | sonar-pro | Fast lookups, < 30 min session |
| `standard` | sonar-pro | sonar-deep-research | Default; most topics |
| `deep` | sonar-pro + targeted follow-up | sonar-deep-research | Contested topics, complex domains |
| `academic` | sonar-deep-research (all 13) | sonar-deep-research | Formal research output; warn on cost first |

---

## Knowledge Graph and Wiki Trail

The Council doesn't start from scratch every session. It builds.

Each session writes to:
```
knowledge-graph/
  topic-index.md        ← [[wikilinks]] indexed by topic
  confirmed-facts.md    ← claims confirmed by 3+ independent researchers
  disputed-claims.md    ← active contradictions with source refs
  session-log.md        ← per-session summary for cross-session learning
wiki/
  entities.md           ← named entities, concepts, orgs — all interlinked
  [topic-slug].md       ← per-topic wiki pages, auto-generated from synthesis
```

Wiki pages use `[[wikilinks]]` — the same Obsidian-compatible convention from
Karpathy's LLM Wiki model. An agent can enter any entity and follow connections
outward through related concepts, disputed claims, confirmed facts, and prior
research threads. The graph doesn't replace the synthesis — it augments navigation.

Cross-session benefit: if The Scientist found a high-quality meta-analysis on
`[[vaccine efficacy]]` in session one, session two on `[[herd immunity]]` starts
knowing that link exists and what it confirmed. No redundant searching.

See `knowledge-graph/README.md` for graph conventions and `[[wikilink]]` schema.

---

## Input Contract

```yaml
# Required
research_topic:       string

# Optional with defaults
depth_level:          quick|standard|deep|academic   # default: standard
domain_constraints:   []        # e.g. ["peer-reviewed only", "UK sources", "post-2020"]
excluded_angles:      []        # skip named researchers if redundant for this topic
output_format:        report|raw|summary|wiki  # default: report
language:             string    # default: English (UK)

# Session management
session_id:           string    # auto-generated if omitted; format: session-YYYY-MM-DD-NNN
prior_session_id:     string    # optional; explicitly link to a prior session

# v3 fields
audience:             analyst|journalist|policy_maker|technical_specialist|general_public
                      # default: analyst; auto-detected from output_format if omitted
domain_class:         scientific_medical|legal_regulatory|technology_ai|political|
                      economic_financial|social_cultural|general
                      # optional override; auto-detected from topic if omitted
decay_class_override: stable|slow|medium|fast|breaking
                      # optional; overrides domain default temporal decay class

# Cost control
cost_warning_ack:     bool      # must be true for academic depth; session halts if false
```

---

## Output Contract

```yaml
# Session metadata
session_id:           string
topic:                string
depth_level:          string
domain_class:         string                  # detected or overridden
audience_persona:     string                  # detected or declared

# Core findings
executive_summary:    string                  # < 300 words; audience-calibrated

researcher_findings:                          # one entry per agent (12 + contrarian)
  - researcher:       string
    lens:             string
    findings:         string
    citations:        []                      # global [SOURCE_N] refs
    heuristic_confidence:   float             # raw from citation count
    propagated_confidence:  float             # after ST-5c penalty
    temporal_note:    string                  # from ST-5b
    domain_weight:    float                   # from ST-3b domain-router
    status:           OK|UNAVAILABLE

contrarian_brief:
  findings:           string
  citations:          []
  direct_contradictions: []                   # contradiction IDs
  steelman_outcomes:  []                      # steelman result per challenged claim

# Contradiction map
contradiction_map:
  - id:               string                  # e.g. C001
    type:             TYPE_A|B|C|D|E
    priority:         CRITICAL|HIGH|MEDIUM|LOW
    claim_a:          {researcher, text, citation, confidence}
    claim_b:          {researcher, text, citation, confidence}
    steelman:         {claim, best_case, citations, outcome, outcome_note}
    resolution_status: CONFIRMED|DISPUTED|DEFINITIONAL|NEEDS_MORE|TYPE_E_STALE
    resolution_note:  string
    recommended_query: string

# Synthesis
synthesis:            string                  # full structured report body

# Gaps
gaps:
  - description:      string
    why_it_matters:   string
    best_lens:        string
    follow_up_query:  string

# Source registry
source_registry:
  - id:               int
    url:              string
    tier:             TIER_1|TIER_2|TIER_3|TIER_4
    decay_class:      stable|slow|medium|fast|breaking
    source_date:      string|null
    citation_depth:   PRIMARY|SECONDARY|TERTIARY|QUATERNARY+
    temporal_penalty: float
    propagation_penalty: float
    final_confidence_weight: float
    found_by:         []
    convergent:       bool

# Confidence dashboard
confidence_dashboard:
  - section:          string
    base_confidence:  float
    after_temporal:   float
    after_propagation: float
    final:            HIGH|MEDIUM|LOW
    caveats:          string

# Navigation
recommended_queries:  []
knowledge_graph_diff:
  - action:           ADDED|UPDATED|DISPUTED|FLAGGED
    entity:           string
    wikilink:         string
    session:          string
spider_trail:
  - concept:          string
    links:            []

# Cost and resource
tokens_used:          int
researchers_unavailable: []
cost_warning_surfaced: bool
```

---

## Sub-skill Files

Load on demand. Never all at once — token discipline.

| File | Load when |
|---|---|
| `subskills/session-data-schema.md` | ST-1 initialisation; any phase needing to know what prior phases produced |
| `subskills/sonar-api-layer.md` | Constructing or parsing API calls |
| `subskills/researcher-prompt-library.md` | Building agent system prompts |
| `subskills/domain-router.md` | ST-3b: researcher calibration per domain class |
| `subskills/contradiction-engine.md` | ST-6: cross-checking outputs |
| `subskills/steelman-engine.md` | ST-6b: best-case defence before contradiction logging |
| `subskills/synthesis-engine.md` | ST-8: writing the master report |
| `subskills/citation-normaliser.md` | ST-5: deduplication and registry |
| `subskills/temporal-layer.md` | ST-5b: decay tags and recency-weighted confidence |
| `subskills/confidence-propagation.md` | ST-5c: confidence degradation through citation chains |
| `subskills/audience-calibrator.md` | ST-8a: synthesis register per audience persona |
| `subskills/quality-checker.md` | ST-10: self-evaluation and Kaizen signals |
| `knowledge-graph/README.md` | Any knowledge graph read/write operation |
| `wiki/entities.md` | Entity lookup and wiki trail construction |
| `wiki/_template.md` | ST-8 Step 13: generating per-topic wiki pages |

---

## Ecosystem Contracts

Bidirectional. Full details in `REFERENCE.md`.

| | Skill | What passes |
|---|---|---|
| → | book-knowledge-extraction | Synthesis → reusable skill extraction |
| → | spider-web-analyst | Contradiction map → system pressure analysis |
| → | llm-white-paper-strategist | Synthesis + registry → white paper |
| → | magazine-writer | Synthesis + angles → long-form feature |
| → | humanizer | Final report → AI register removal |
| ← | skill-builder | Audits and Kaizen passes |
| ← | router | Topic + depth dispatch |
| ← | book-knowledge-extraction | Structured extracts → knowledge graph |

---

## Feedback Loops

### Positive signals (reinforce)
- Contradiction map surfaces a finding the user confirms was the key insight
- Knowledge graph reduces redundant queries by > 20% in repeat-topic sessions
- Contrarian directly targets a finding that is later verified as wrong
- Source registry shows > 60% TIER_1/2 citations across the session
- User rates report actionable without requesting clarification

### Negative signals (trigger Kaizen)
- Any researcher returns < 3 citations → prompt revision needed
- Synthesis makes an unsourced claim → synthesis-engine.md defect
- Contrarian agrees with majority → temperature or brief too conservative
- Same contradiction appears in consecutive sessions → not being resolved or escalated
- Knowledge graph grows but is never queried → integration check needed
- User required follow-up to get information that should have been in ST-2

### Self-improvement rule
After every session: test one assumption. "Did the Knowledge Graph check (ST-2)
materially reduce the work?" If not, the graph integration is decorative — fix it.
"Did the Contrarian produce something the 12 researchers missed?" If not — the
adversarial temperature needs raising or the brief needs sharpening.

---

## Operating Rules

1. Sequential thinking inside every phase. Number the steps. No silent skips.
2. Information flows both ways. Phase ST-6 can send a finding back to a researcher
   for a targeted follow-up before synthesis begins.
3. The Contrarian is never softened. Their brief is adversarial by design.
   If the synthesis smooths over the contrarian, that's a defect, not a polish.
4. Confidence scores are not decoration. LOW confidence findings are labelled LOW,
   not elided or averaged upward.
5. Explicit gap logging. Every session must name at least three things it couldn't
   verify. A report with no gaps is lying.
6. Citation discipline. Every synthesis claim carries a source tag. No exceptions.
7. Cross-fertilisation. At every phase boundary, ask whether another installed
   skill could handle part of the output better. Route if yes.
8. Knowledge graph first. Check before searching. Don't pay twice for the same fact.
9. Token discipline. Load one sub-skill at a time. The Perplexity Skills team
   found that every sentence has a token tax. Keep sub-skills lean.
10. Hierarchy in the wiki. If a topic has > 20 entities, create subject-area
    groupings first. Don't make agents choose from a flat list of 200 links.

---

## Running the scripts

This skill ships with a `scripts/` directory containing real Python implementations
of every processing phase. Call them from the shell rather than
working through the pseudocode in the sub-skill files.

```
scripts/
  run_council.py       ← main orchestrator; run this
  session.py           ← SessionData, session ID, safe KG writes, cost estimation
  dispatch.py          ← async Sonar API calls, retry, response parsing
  domain.py            ← domain classification and researcher calibration
  normalise.py         ← citation deduplication and TIER tagging
  temporal.py          ← decay class detection and confidence penalties
  kg_write.py          ← all knowledge graph and wiki filesystem writes
  kg_read.py           ← ST-2: parse confirmed facts, pick the relevant ones, next fact id
tests/
  test_scripts.py      ← regression suite, no network needed
```

Run the tests after touching any script: `python3 -I -m unittest discover -s tests`.
Model names are resolved in one place (`session.resolve_model`). If Perplexity renames a model,
set `QC_MODEL_SONAR_PRO` (and friends) in the environment rather than editing code.

**Usage:**

```bash
# Check cost before committing to academic depth
python scripts/session.py --topic "your topic" --depth academic --estimate-only

# Run a full session
python scripts/run_council.py \
  --topic "your topic" \
  --depth standard \
  --audience analyst \
  --kg-dir ./knowledge-graph \
  --wiki-dir ./wiki \
  --output-dir ./output
```

Output is written to `./output/{session-id}-research.json`. Load this file
and run synthesis + contradiction mapping as the reasoning step (ST-6, ST-8).

The knowledge graph writes to real files on disk — version them in git,
open them in Obsidian, pipe them into other skills.

**Install dependencies:**

```bash
pip install aiohttp
export PERPLEXITY_API_KEY=your_key_here
```

---

## Kaizen Log

Full history in `REFERENCE.md`. Summary:

| Pass | Version | What changed |
|---|---|---|
| 0–5 | 1.0.0–2.0.0 | Initial build → KG → width-scaling → token discipline → bidirectional flow → self-eval |
| 6–10 | 3.0.0 | Steelman engine, domain router, temporal layer, confidence propagation, audience calibration |
| 11 | 3.1.0 | Command-line port — scripts/ directory, real async Python, persistent filesystem KG |
| 12 | 3.2.0 | Script defects closed (see REFERENCE.md), ST-2 reads the graph back, tests/ added |

---

## Token Limit Protocol

If response limit reached mid-task: stop at a clean phase boundary.
Add: `CONTINUATION POINT: resuming ST-[N], step [N]`.
On continuation: resume from that exact point. No preamble. No restatement.
