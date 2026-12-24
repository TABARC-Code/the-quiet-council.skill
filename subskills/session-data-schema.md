# Session Data Schema

Part of: the-quiet-council v3.2.1
Load when: any phase needs to know what it receives from the prior phase.

This is the internal state object that flows through ST-1 → ST-10.
It is NOT the output contract (that's in SKILL.md). This is the working
state that only the orchestrator and sub-skills see.

Every phase reads from SessionData and writes back to it.
No phase invents its own private state. Everything goes through this object.

---

## Why this exists

Without a defined inter-phase object, every sub-skill makes assumptions about
what the previous phase produced. Those assumptions diverge. The domain-router
assumes a list of query strings. The sonar-api-layer assumes a list of payloads.
The citation-normaliser assumes a list of parsed responses. If those assumptions
aren't written down, they break silently.

This schema is the contract. Any change to what a phase produces must be
reflected here, and any consuming phase must be updated to match.

---

## SessionData schema

```python
from dataclasses import dataclass, field
from typing import Optional

@dataclass
class SourceEntry:
    id: int
    url: str
    tier: str                           # TIER_1 | TIER_2 | TIER_3 | TIER_4
    decay_class: Optional[str] = None   # stable|slow|medium|fast|breaking
    source_date: Optional[str] = None   # ISO date or None
    citation_depth: Optional[str] = None  # PRIMARY|SECONDARY|TERTIARY|QUATERNARY+
    temporal_penalty: float = 0.0
    propagation_penalty: float = 0.0
    final_confidence_weight: float = 1.0
    found_by: list[str] = field(default_factory=list)
    convergent: bool = False

@dataclass
class ResearcherOutput:
    researcher: str
    lens: str
    status: str                         # OK | UNAVAILABLE
    content: str = ""
    citations: list[str] = field(default_factory=list)
    citation_map: dict = field(default_factory=dict)   # local [SOURCE_N] -> url
    heuristic_confidence: str = "low"  # from citation count heuristic
    propagated_confidence: float = 0.0  # after ST-5c
    temporal_note: str = ""
    domain_weight: float = 1.0          # from domain-router ST-3b
    model: str = ""
    tokens_used: int = 0
    error: Optional[str] = None

@dataclass
class ContradictionEntry:
    id: str                             # e.g. C001
    type: str                           # TYPE_A|B|C|D|E
    priority: str                       # CRITICAL|HIGH|MEDIUM|LOW
    claim_a: dict                       # {researcher, text, citation, confidence}
    claim_b: dict
    steelman: Optional[dict] = None     # populated by ST-6b
    resolution_status: str = "NEEDS_MORE"
    resolution_note: str = ""
    recommended_query: str = ""

@dataclass
class SessionData:
    # Set at ST-1
    session_id: str                     # format: session-YYYY-MM-DD-NNN
    topic: str
    depth_level: str = "standard"
    domain_constraints: list[str] = field(default_factory=list)
    excluded_angles: list[str] = field(default_factory=list)
    output_format: str = "report"
    language: str = "English (UK)"
    audience: str = "analyst"
    cost_warning_ack: bool = False
    prior_session_id: Optional[str] = None

    # Set at ST-2 (knowledge graph check)
    prior_confirmed_facts: list[dict] = field(default_factory=list)
    prior_disputed_claims: list[dict] = field(default_factory=list)
    kg_check_completed: bool = False
    stale_facts_flagged: list[dict] = field(default_factory=list)

    # Set at ST-3 / ST-3b (decomposition + domain routing)
    domain_class: str = "GENERAL"
    researcher_weights: dict = field(default_factory=dict)  # {researcher: float}
    temperature_overrides: dict = field(default_factory=dict)
    prompt_addenda: dict = field(default_factory=dict)
    researcher_queries: list[dict] = field(default_factory=list)  # [{researcher, query, system_prompt}]

    # Set at ST-4 (dispatch)
    researcher_outputs: list[ResearcherOutput] = field(default_factory=list)
    total_tokens_used: int = 0
    researchers_unavailable: list[str] = field(default_factory=list)

    # Set at ST-5 (citation harvest)
    source_registry: list[SourceEntry] = field(default_factory=list)
    researcher_maps: dict = field(default_factory=dict)  # {researcher: {local->global}}
    convergent_sources: list[int] = field(default_factory=list)

    # Set at ST-5b (temporal layer)
    decay_class: str = "MEDIUM"
    temporal_penalties_applied: bool = False

    # Set at ST-5c (confidence propagation)
    propagation_applied: bool = False
    citation_chain_deep_flags: list[str] = field(default_factory=list)  # [SOURCE_N]

    # Set at ST-6 / ST-6b (contradiction map + steelman)
    contradiction_map: list[ContradictionEntry] = field(default_factory=list)
    followup_queries_fired: list[dict] = field(default_factory=list)
    steelman_results: list[dict] = field(default_factory=list)

    # Set at ST-7 (knowledge graph update)
    kg_update_completed: bool = False
    kg_write_failures: list[str] = field(default_factory=list)  # log partial failures
    entities_added: list[str] = field(default_factory=list)
    confirmed_facts_added: int = 0
    disputed_claims_added: int = 0
    type_e_flags: list[dict] = field(default_factory=list)

    # Set at ST-8a / ST-8 (audience calibration + synthesis)
    audience_persona: str = "ANALYST"
    calibration_config: dict = field(default_factory=dict)
    synthesis_completed: bool = False
    wiki_page_generated: str = ""  # path to generated wiki/{slug}.md

    # Set at ST-9 (output)
    output_ready: bool = False
    route_after_output: Optional[str] = None  # e.g. "magazine-writer"

    # Set at ST-10 (self-evaluation)
    checklist_pass: bool = False
    failed_checklist_items: list[str] = field(default_factory=list)
    kaizen_flags: list[dict] = field(default_factory=list)
    session_notes: str = ""
```

---

## Phase handoff protocol

Each phase MUST:
1. Read only from SessionData fields written by prior phases
2. Write its outputs to the designated SessionData fields above
3. Not modify fields owned by other phases (e.g. ST-5 must not overwrite ST-4 outputs)
4. Set a completion flag (e.g. `kg_check_completed`, `propagation_applied`) so
   downstream phases can verify prerequisites were met

---

## Error handling for KG writes (Fix for audit defect 9)

If any write to the knowledge graph files fails during ST-7:

```python
def safe_kg_write(session: SessionData, filepath: str, content: str) -> bool:
    """
    Append-safe write. Does not overwrite existing file contents.
    On failure: logs to session.kg_write_failures; does not raise.
    Returns True on success, False on failure.
    """
    try:
        with open(filepath, 'a', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception as e:
        session.kg_write_failures.append(f"{filepath}: {str(e)}")
        return False
```

If `kg_write_failures` is non-empty at ST-10:
- Log `KG_WRITE_FAILURE` Kaizen flag
- Note in session_notes which writes failed
- Do NOT corrupt existing KG files by partial overwrites
- Session synthesis proceeds — KG failure is not a synthesis failure

---

## Session ID generation

```python
import datetime

def generate_session_id(prior_sessions: list[str]) -> str:
    """
    Format: session-YYYY-MM-DD-NNN
    NNN is a zero-padded counter for sessions on the same date.
    Increments from existing sessions in session-log.md for that date.
    """
    today = datetime.date.today().isoformat()
    existing = [s for s in prior_sessions if s.startswith(f"session-{today}")]
    n = len(existing) + 1
    return f"session-{today}-{n:03d}"
```

Generate at the very start of ST-1, before any other processing.
Store in `SessionData.session_id`. Use consistently across all files this session writes.

---

## Cost estimation (Fix for audit defect 10)

Before ST-4 dispatch, estimate cost and surface it if academic depth requested:

```python
COST_ESTIMATES = {
    # Approximate token costs; update as Perplexity pricing changes
    "sonar":              {"input_per_1k": 0.001, "output_per_1k": 0.001},
    "sonar-pro":          {"input_per_1k": 0.003, "output_per_1k": 0.015},
    "sonar-deep-research":{"input_per_1k": 0.002, "output_per_1k": 0.008,
                           "search_cost": 5.00},  # flat search cost per call
}

def estimate_session_cost(depth_level: str, n_researchers: int = 13) -> dict:
    model_map = {
        "quick":    ("sonar", "sonar-pro"),
        "standard": ("sonar-pro", "sonar-deep-research"),
        "deep":     ("sonar-pro", "sonar-deep-research"),
        "academic": ("sonar-deep-research", "sonar-deep-research"),
    }
    researcher_model, contrarian_model = model_map[depth_level]
    # Rough estimate: 2000 tokens in + 2000 tokens out per researcher call
    r_cost = (n_researchers - 1) * (
        COST_ESTIMATES[researcher_model]["input_per_1k"] * 2 +
        COST_ESTIMATES[researcher_model]["output_per_1k"] * 2 +
        COST_ESTIMATES[researcher_model].get("search_cost", 0)
    )
    c_cost = (
        COST_ESTIMATES[contrarian_model]["input_per_1k"] * 2 +
        COST_ESTIMATES[contrarian_model]["output_per_1k"] * 2 +
        COST_ESTIMATES[contrarian_model].get("search_cost", 0)
    )
    total = r_cost + c_cost
    return {"researcher_cost": r_cost, "contrarian_cost": c_cost,
            "total_estimate": total, "currency": "USD", "note": "approximate"}
```

Surface to user before ST-4 if `depth_level = academic` and `cost_warning_ack` is not set.
Halt session if user doesn't acknowledge. Never silently fire 13 deep-research calls.
