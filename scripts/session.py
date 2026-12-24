"""
session.py — The Quiet Council v3.2.1
SessionData: inter-phase state object flowing ST-1 → ST-10.
Also: session ID generation, safe KG writes, cost estimation.

Author: TABARC-Code
Part of: the-quiet-council skill
"""

from __future__ import annotations

import datetime
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class SourceEntry:
    id: int
    url: str
    tier: str                               # TIER_1 | TIER_2 | TIER_3 | TIER_4
    decay_class: Optional[str] = None       # stable|slow|medium|fast|breaking
    source_date: Optional[str] = None       # ISO date or None
    citation_depth: Optional[str] = None    # PRIMARY|SECONDARY|TERTIARY|QUATERNARY+
    temporal_penalty: float = 0.0
    propagation_penalty: float = 0.0
    final_confidence_weight: float = 1.0
    found_by: list = field(default_factory=list)
    convergent: bool = False


@dataclass
class ResearcherOutput:
    researcher: str
    lens: str
    status: str                             # OK | UNAVAILABLE
    content: str = ""
    citations: list = field(default_factory=list)
    citation_map: dict = field(default_factory=dict)   # local [SOURCE_N] -> url
    heuristic_confidence: str = "low"
    propagated_confidence: float = 0.0
    temporal_note: str = ""
    domain_weight: float = 1.0
    model: str = ""
    tokens_used: int = 0
    error: Optional[str] = None


@dataclass
class ContradictionEntry:
    id: str
    type: str                               # TYPE_A|B|C|D|E
    priority: str                           # CRITICAL|HIGH|MEDIUM|LOW
    claim_a: dict = field(default_factory=dict)
    claim_b: dict = field(default_factory=dict)
    steelman: Optional[dict] = None
    resolution_status: str = "NEEDS_MORE"
    resolution_note: str = ""
    recommended_query: str = ""


@dataclass
class SessionData:
    # Set at ST-1
    session_id: str
    topic: str
    depth_level: str = "standard"
    domain_constraints: list = field(default_factory=list)
    excluded_angles: list = field(default_factory=list)
    output_format: str = "report"
    language: str = "English (UK)"
    audience: str = "analyst"
    cost_warning_ack: bool = False
    prior_session_id: Optional[str] = None

    # Set at ST-2 (knowledge graph check)
    prior_confirmed_facts: list = field(default_factory=list)
    prior_disputed_claims: list = field(default_factory=list)
    kg_check_completed: bool = False
    stale_facts_flagged: list = field(default_factory=list)

    # Set at ST-3 / ST-3b (decomposition + domain routing)
    domain_class: str = "GENERAL"
    researcher_weights: dict = field(default_factory=dict)
    temperature_overrides: dict = field(default_factory=dict)
    prompt_addenda: dict = field(default_factory=dict)
    researcher_queries: list = field(default_factory=list)

    # Set at ST-4 (dispatch)
    researcher_outputs: list = field(default_factory=list)
    total_tokens_used: int = 0
    researchers_unavailable: list = field(default_factory=list)

    # Set at ST-5 (citation harvest)
    source_registry: list = field(default_factory=list)
    researcher_maps: dict = field(default_factory=dict)
    convergent_sources: list = field(default_factory=list)

    # Set at ST-5b (temporal layer)
    decay_class: str = "MEDIUM"
    temporal_penalties_applied: bool = False

    # Set at ST-5c (confidence propagation)
    propagation_applied: bool = False
    citation_chain_deep_flags: list = field(default_factory=list)

    # Set at ST-6 / ST-6b (contradiction map + steelman)
    contradiction_map: list = field(default_factory=list)
    followup_queries_fired: list = field(default_factory=list)
    steelman_results: list = field(default_factory=list)

    # Set at ST-7 (knowledge graph update)
    kg_update_completed: bool = False
    kg_write_failures: list = field(default_factory=list)
    entities_added: list = field(default_factory=list)
    confirmed_facts_added: int = 0
    disputed_claims_added: int = 0
    type_e_flags: list = field(default_factory=list)

    # Set at ST-8a / ST-8 (audience calibration + synthesis)
    audience_persona: str = "ANALYST"
    calibration_config: dict = field(default_factory=dict)
    synthesis_completed: bool = False
    wiki_page_generated: str = ""

    # Set at ST-9 (output)
    output_ready: bool = False
    route_after_output: Optional[str] = None

    # Set at ST-10 (self-evaluation)
    checklist_pass: bool = False
    failed_checklist_items: list = field(default_factory=list)
    kaizen_flags: list = field(default_factory=list)
    session_notes: str = ""

    def to_dict(self) -> dict:
        """Serialise to dict for JSON storage."""
        import dataclasses
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "SessionData":
        """Deserialise from dict."""
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


# ---------------------------------------------------------------------------
# Session ID generation
# ---------------------------------------------------------------------------

def generate_session_id(kg_dir: Path) -> str:
    """
    Format: session-YYYY-MM-DD-NNN
    NNN increments from existing sessions logged today in kg_dir/session-log.md.
    """
    today = datetime.date.today().isoformat()
    log_path = kg_dir / "session-log.md"
    count = 0
    if log_path.exists():
        text = log_path.read_text(encoding="utf-8")
        count = len(re.findall(rf"session-{today}-\d{{3}}", text))
    return f"session-{today}-{count + 1:03d}"


# ---------------------------------------------------------------------------
# Safe KG writes — append-only; failures logged, never raised
# ---------------------------------------------------------------------------

def safe_kg_write(session: SessionData, filepath: Path, content: str) -> bool:
    """
    Append content to a KG markdown file.
    On failure: logs to session.kg_write_failures; does not raise.
    Never overwrites — only appends.
    Returns True on success.
    """
    try:
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "a", encoding="utf-8") as f:
            f.write(content)
        return True
    except Exception as e:
        session.kg_write_failures.append(f"{filepath}: {e}")
        return False


def save_session_state(session: SessionData, kg_dir: Path) -> bool:
    """
    Persist the full SessionData object as JSON.
    Allows resuming a session or inspecting state after the fact.
    """
    state_path = kg_dir / f"{session.session_id}-state.json"
    try:
        state_path.write_text(
            json.dumps(session.to_dict(), indent=2, default=str),
            encoding="utf-8"
        )
        return True
    except Exception as e:
        session.kg_write_failures.append(f"state save: {e}")
        return False


def load_session_state(session_id: str, kg_dir: Path) -> Optional[SessionData]:
    """Load a prior session state from JSON. Returns None if not found."""
    state_path = kg_dir / f"{session_id}-state.json"
    if not state_path.exists():
        return None
    try:
        data = json.loads(state_path.read_text(encoding="utf-8"))
        return SessionData.from_dict(data)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Cost estimation — surface before academic dispatch
# ---------------------------------------------------------------------------

# Rough USD costs per 1k tokens. These are working estimates, NOT checked against
# Perplexity's current price list: verify at https://docs.perplexity.ai before
# trusting a figure, and edit the table when the prices move.
COST_ESTIMATES = {
    "sonar":               {"input_per_1k": 0.001, "output_per_1k": 0.001, "search_flat": 0.00},
    "sonar-pro":           {"input_per_1k": 0.003, "output_per_1k": 0.015, "search_flat": 0.00},
    "sonar-deep-research": {"input_per_1k": 0.002, "output_per_1k": 0.008, "search_flat": 5.00},
}

# One map for every script. Aliases on the left of each pair are the names used in
# COST_ESTIMATES; resolve_model() turns an alias into the string sent to the API.
MODEL_MAP = {
    "quick":    ("sonar",               "sonar-pro"),
    "standard": ("sonar-pro",           "sonar-deep-research"),
    "deep":     ("sonar-pro",           "sonar-deep-research"),
    "academic": ("sonar-deep-research", "sonar-deep-research"),
}


def resolve_model(alias: str) -> str:
    """
    API model string for an alias. Perplexity has changed its naming (bare names
    versus a 'perplexity/' prefix), so set QC_MODEL_<ALIAS> (dashes as underscores,
    upper case) to override without editing code, e.g. QC_MODEL_SONAR_PRO=perplexity/sonar-pro.
    """
    return os.environ.get("QC_MODEL_" + alias.upper().replace("-", "_"), alias)


def estimate_session_cost(depth_level: str, n_researchers: int = 12) -> dict:
    """
    Rough cost estimate before dispatch. Assumes 2k tokens in + 2k out per call.
    Search flat cost added per call for models that charge it.
    """
    researcher_model, contrarian_model = MODEL_MAP.get(depth_level, ("sonar-pro", "sonar-deep-research"))
    r_cfg = COST_ESTIMATES[researcher_model]
    c_cfg = COST_ESTIMATES[contrarian_model]

    r_cost = n_researchers * (r_cfg["input_per_1k"] * 2 + r_cfg["output_per_1k"] * 2 + r_cfg["search_flat"])
    c_cost = c_cfg["input_per_1k"] * 2 + c_cfg["output_per_1k"] * 2 + c_cfg["search_flat"]

    return {
        "researcher_model": researcher_model,
        "contrarian_model": contrarian_model,
        "researcher_cost_usd": round(r_cost, 4),
        "contrarian_cost_usd": round(c_cost, 4),
        "total_estimate_usd": round(r_cost + c_cost, 4),
        "note": "Approximate: 2k tokens in and 2k out per call, prices unverified. Verify against current "
                "Perplexity pricing before relying on it."
    }


def check_api_key() -> str:
    """
    Verify PERPLEXITY_API_KEY is present in the environment.
    Exits with a clear message if not — better than failing 13 calls in.
    Returns the key if found.
    """
    key = os.environ.get("PERPLEXITY_API_KEY", "").strip()
    if not key:
        print(
            "\n[QUIET COUNCIL] FATAL: PERPLEXITY_API_KEY not set.\n"
            "Export it before running:\n"
            "  export PERPLEXITY_API_KEY=your_key_here\n",
            file=sys.stderr
        )
        sys.exit(1)
    return key


# ---------------------------------------------------------------------------
# CLI — called by SKILL.md at ST-1
# ---------------------------------------------------------------------------

def build_parser():
    import argparse
    parser = argparse.ArgumentParser(description="Quiet Council — session initialisation")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--depth", default="standard", choices=["quick", "standard", "deep", "academic"])
    parser.add_argument("--audience", default="analyst")
    parser.add_argument("--kg-dir", default="./knowledge-graph")
    parser.add_argument("--estimate-only", action="store_true")
    parser.add_argument("--ack", action="store_true", help="acknowledge the academic-depth cost warning")
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()

    if args.estimate_only:
        print(json.dumps(estimate_session_cost(args.depth), indent=2))
        sys.exit(0)

    api_key = check_api_key()
    kg_dir = Path(args.kg_dir)
    session_id = generate_session_id(kg_dir)

    if args.depth == "academic":
        est = estimate_session_cost(args.depth)
        print(
            f"\n[QUIET COUNCIL] COST WARNING — academic depth.\n"
            f"Estimated cost: ${est['total_estimate_usd']} USD (unverified prices)\n"
            f"({est['researcher_model']} x 12 researchers + {est['contrarian_model']} contrarian)\n"
            f"Pass --ack to proceed.\n"
        )
        if not args.ack:
            sys.exit(1)

    session = SessionData(session_id=session_id, topic=args.topic,
                          depth_level=args.depth, audience=args.audience, cost_warning_ack=args.ack)
    save_session_state(session, kg_dir)
    print(json.dumps({"session_id": session_id, "status": "initialised"}))
