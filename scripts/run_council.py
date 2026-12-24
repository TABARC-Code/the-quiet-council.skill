"""
run_council.py — The Quiet Council v3.2.1
Main orchestrator. Wires ST-1 through ST-10 into a single entry point.
Calls the other scripts in sequence. Persists state to the knowledge graph.

Usage:
    python scripts/run_council.py --topic "your topic" [--depth standard] [--audience analyst]

Author: TABARC-Code
Part of: the-quiet-council skill
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

# Add scripts dir to path so sibling modules import cleanly
sys.path.insert(0, str(Path(__file__).parent))

from session import (
    SessionData, generate_session_id, save_session_state,
    check_api_key, estimate_session_cost, safe_kg_write, MODEL_MAP
)
from kg_read import load_confirmed_facts, relevant
from domain import classify_domain
from dispatch import run_dispatch, build_researcher_request
from normalise import normalise_citations, remap_content
from temporal import apply_temporal_to_registry, check_confirmed_facts_staleness, DOMAIN_DECAY_DEFAULTS
from kg_write import (
    write_confirmed_fact, write_disputed_claim,
    update_topic_index, write_session_log_entry, generate_wiki_page, _slug
)

# ---------------------------------------------------------------------------
# Researcher registry
# ---------------------------------------------------------------------------

RESEARCHERS = [
    {"name": "The Historian",    "lens": "Chronological context, precedent, origin",             "temperature": 0.25},
    {"name": "The Scientist",    "lens": "Empirical evidence, peer review, data",                 "temperature": 0.20},
    {"name": "The Economist",    "lens": "Markets, incentives, cost-benefit",                     "temperature": 0.30},
    {"name": "The Sociologist",  "lens": "Social structures, culture, groups",                    "temperature": 0.35},
    {"name": "The Technologist", "lens": "Systems, mechanisms, implementation",                   "temperature": 0.30},
    {"name": "The Ethicist",     "lens": "Moral frameworks, harm, fairness",                     "temperature": 0.40},
    {"name": "The Lawyer",       "lens": "Regulatory landscape, precedent, risk",                 "temperature": 0.20},
    {"name": "The Psychologist", "lens": "Cognition, motivation, behaviour",                      "temperature": 0.30},
    {"name": "The Journalist",   "lens": "Public record, narrative, power",                       "temperature": 0.50},
    {"name": "The Futurist",     "lens": "Trends, forecasts, second-order effects",               "temperature": 0.50},
    {"name": "The Practitioner", "lens": "Ground-level reality, friction",                        "temperature": 0.40},
    {"name": "The Philosopher",  "lens": "Foundational assumptions, epistemology",                "temperature": 0.35},
    {"name": "The Contrarian",   "lens": "Inversion, adversarial challenge, what everyone missed","temperature": 0.70},
]

TOPIC_QUERY_TEMPLATE = """Research the following topic from your designated analytical lens only.

TOPIC: {topic}

{prior_knowledge}

Return your findings in this exact structure:

1. SUMMARY (3–5 sentences — the key finding from your lens)
2. KEY FINDINGS (numbered list, each with inline citation [SOURCE_N])
3. SUPPORTING DETAIL (evidence, data, methodology notes where relevant)
4. CONFIDENCE ASSESSMENT
   - Overall: HIGH / MEDIUM / LOW
   - Justification: (1–2 sentences)
5. KNOWLEDGE GAPS
   - What you could not find or verify from your lens
   - What a follow-up query from your lens would target next

Every claim requires a citation. If you cannot find credible sources, do not make the claim."""


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

def run(
    topic: str,
    depth_level: str = "standard",
    audience: str = "analyst",
    domain_constraints: list | None = None,
    kg_dir: Path = Path("./knowledge-graph"),
    wiki_dir: Path = Path("./wiki"),
    output_dir: Path = Path("./output"),
    ack_cost: bool = False,
) -> dict:

    kg_dir.mkdir(parents=True, exist_ok=True)
    wiki_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # ST-1: Intake
    # ------------------------------------------------------------------
    print("[ST-1] Intake and initialisation...")
    api_key = check_api_key()

    if depth_level == "academic" and not ack_cost:
        est = estimate_session_cost(depth_level)
        print(
            f"\n  COST WARNING — academic depth\n"
            f"  Estimated: ${est['total_estimate_usd']} USD\n"
            f"  Pass --ack to proceed.\n"
        )
        sys.exit(1)

    session_id = generate_session_id(kg_dir)
    session = SessionData(
        session_id=session_id,
        topic=topic,
        depth_level=depth_level,
        domain_constraints=domain_constraints or [],
        audience=audience,
        cost_warning_ack=ack_cost,
    )
    print(f"  Session: {session_id}")

    # ------------------------------------------------------------------
    # ST-2: Knowledge graph check
    # ------------------------------------------------------------------
    print("[ST-2] Knowledge graph check...")
    prior_disputes: list[dict] = []
    topic_index_path = kg_dir / "topic-index.md"
    confirmed_path = kg_dir / "confirmed-facts.md"
    all_facts = load_confirmed_facts(confirmed_path)
    prior_facts = relevant(all_facts, topic)
    if all_facts:
        print(f"  {len(all_facts)} confirmed facts on file, {len(prior_facts)} relevant to this topic.")
    stale = check_confirmed_facts_staleness(prior_facts, classify_domain(topic, domain_constraints)["domain_class"])
    session.stale_facts_flagged = [f["id"] for f in stale]
    session.kg_check_completed = True
    session.prior_confirmed_facts = prior_facts

    # ------------------------------------------------------------------
    # ST-3: Decomposition
    # ------------------------------------------------------------------
    print("[ST-3] Topic decomposition...")
    prior_knowledge_block = ""
    if prior_facts:
        lines = ["PRIOR CONFIRMED KNOWLEDGE (do not re-research; extend beyond this):"]
        for f in prior_facts[:5]:
            lines.append(f"- {f.get('claim', '')}")
        prior_knowledge_block = "\n".join(lines)

    # ------------------------------------------------------------------
    # ST-3b: Domain routing
    # ------------------------------------------------------------------
    print("[ST-3b] Domain routing...")
    domain_config = classify_domain(topic, domain_constraints)
    session.domain_class = domain_config["domain_class"]
    session.researcher_weights = domain_config["researcher_weights"]
    session.temperature_overrides = domain_config["temperature_overrides"]
    session.prompt_addenda = domain_config["prompt_addenda"]
    print(f"  Domain class: {session.domain_class}")

    # Choose models
    researcher_model, contrarian_model = MODEL_MAP.get(depth_level, MODEL_MAP["standard"])

    # Build payloads
    payloads: list[tuple[str, dict]] = []
    all_addenda = domain_config["prompt_addenda"].get("all", "")
    for r in RESEARCHERS:
        name = r["name"]
        is_contrarian = name == "The Contrarian"
        model = contrarian_model if is_contrarian else researcher_model
        temp = domain_config["temperature_overrides"].get(name, r["temperature"])
        specific_addendum = domain_config["prompt_addenda"].get(name, "")
        addendum_block = "\n".join(filter(None, [all_addenda, specific_addendum]))

        system_prompt = (
            f"You are {name}, a research specialist. Your lens: {r['lens']}. "
            f"Stay strictly within your analytical lens.\n"
            + (f"\nDomain guidance: {addendum_block}" if addendum_block else "")
        )
        query = TOPIC_QUERY_TEMPLATE.format(
            topic=topic,
            prior_knowledge=prior_knowledge_block,
        )
        payload = build_researcher_request(
            system_prompt=system_prompt,
            topic_query=query,
            model=model,
            temperature=temp,
        )
        payloads.append((name, payload))

    # ------------------------------------------------------------------
    # ST-4: Dispatch
    # ------------------------------------------------------------------
    print(f"[ST-4] Dispatching {len(payloads)} agents...")
    results = run_dispatch(payloads, api_key)

    for r in results:
        # Match lens from registry
        match = next((reg for reg in RESEARCHERS if reg["name"] == r.researcher), None)
        if match:
            r.lens = match["lens"]
        r.domain_weight = session.researcher_weights.get(r.researcher, 1.0)

    session.researcher_outputs = results
    session.researchers_unavailable = [r.researcher for r in results if r.status == "UNAVAILABLE"]
    session.total_tokens_used = sum(r.tokens_used for r in results)
    print(f"  OK: {len(results) - len(session.researchers_unavailable)}/{len(results)}  "
          f"Unavailable: {session.researchers_unavailable or 'none'}")

    # ------------------------------------------------------------------
    # ST-5: Citation harvest
    # ------------------------------------------------------------------
    print("[ST-5] Citation harvest and normalisation...")
    outputs_as_dicts = [
        {"researcher": r.researcher, "citation_map": r.citation_map}
        for r in results if r.status == "OK"
    ]
    norm = normalise_citations(outputs_as_dicts)
    session.researcher_maps = norm["researcher_maps"]
    session.convergent_sources = norm["convergent_sources"]

    # Build source registry list
    session.source_registry = list(norm["source_data"].values())

    # Remap content in researcher outputs
    for r in results:
        if r.status == "OK":
            rmap = norm["researcher_maps"].get(r.researcher, {})
            r.content = remap_content(r.content, rmap)

    s = norm["summary"]
    print(f"  Total sources: {s['total']}  TIER1/2: {s['tier_1']+s['tier_2']}  "
          f"Convergent: {s['convergent']}  TIER4 warning: {s['tier_4'] > 5}")

    # ------------------------------------------------------------------
    # ST-5b: Temporal sensitivity
    # ------------------------------------------------------------------
    print("[ST-5b] Temporal sensitivity...")
    session.source_registry = apply_temporal_to_registry(
        session.source_registry, session.domain_class
    )
    session.temporal_penalties_applied = True

    # ------------------------------------------------------------------
    # ST-5c: Confidence propagation — handled in synthesis; flag here
    # ------------------------------------------------------------------
    print("[ST-5c] Confidence propagation flagging...")
    for entry in session.source_registry:
        url = entry.get("url", "")
        tier = entry.get("tier", "TIER_3")
        if tier == "TIER_1":
            entry["citation_depth"] = "PRIMARY"
        elif tier == "TIER_2":
            entry["citation_depth"] = "SECONDARY"
        else:
            entry["citation_depth"] = "TERTIARY"
    session.propagation_applied = True

    # ------------------------------------------------------------------
    # ST-6 / ST-6b: Contradiction map + steelman
    # Not scripted: whoever runs the skill does this step, so save state for it
    # ------------------------------------------------------------------
    print("[ST-6] Contradiction mapping — left for the synthesis step...")
    save_session_state(session, kg_dir)

    # ------------------------------------------------------------------
    # ST-7: Knowledge graph update
    # ------------------------------------------------------------------
    print("[ST-7] Knowledge graph update...")
    # Extract spider trail from researcher outputs (entity mentions)
    key_entities = _extract_entities(results)

    ok = update_topic_index(
        topic=topic,
        session_id=session_id,
        key_entities=[e["concept"] for e in key_entities[:8]],
        confirmed_count=session.confirmed_facts_added,
        dispute_count=session.disputed_claims_added,
        confidence="MEDIUM",      # updated after synthesis
        kg_dir=kg_dir,
        failures=session.kg_write_failures,
    )
    session.kg_update_completed = ok

    # ------------------------------------------------------------------
    # ST-8a: Audience calibration
    # ------------------------------------------------------------------
    print(f"[ST-8a] Audience calibration: {audience}...")
    session.audience_persona = audience.upper()

    # ------------------------------------------------------------------
    # ST-8: Synthesis — write a structured output file for the synthesis step
    # ------------------------------------------------------------------
    print("[ST-8] Saving research outputs for synthesis...")
    output_data = {
        "session_id": session_id,
        "topic": topic,
        "depth_level": depth_level,
        "domain_class": session.domain_class,
        "audience_persona": session.audience_persona,
        "researchers": [
            {
                "researcher": r.researcher,
                "lens": r.lens,
                "status": r.status,
                "content": r.content,
                "heuristic_confidence": r.heuristic_confidence,
                "domain_weight": r.domain_weight,
                "tokens_used": r.tokens_used,
            }
            for r in results
        ],
        "source_registry": session.source_registry,
        "convergent_sources": session.convergent_sources,
        "kg_write_failures": session.kg_write_failures,
        "researchers_unavailable": session.researchers_unavailable,
    }
    output_file = output_dir / f"{session_id}-research.json"
    output_file.write_text(json.dumps(output_data, indent=2, default=str), encoding="utf-8")

    # ------------------------------------------------------------------
    # ST-8 cont: Generate wiki page
    # ------------------------------------------------------------------
    template_path = wiki_dir / "_template.md"
    if template_path.exists():
        wiki_path = generate_wiki_page(
            topic=topic,
            session_id=session_id,
            executive_summary="*(Generated by synthesis — see research JSON)*",
            key_entities=key_entities,
            confirmed_facts=[],
            active_disputes=[],
            recommended_queries=[],
            template_path=template_path,
            wiki_dir=wiki_dir,
            failures=session.kg_write_failures,
        )
        session.wiki_page_generated = wiki_path

    # ------------------------------------------------------------------
    # ST-9: Output
    # ------------------------------------------------------------------
    print("[ST-9] Output ready.")
    session.output_ready = True
    save_session_state(session, kg_dir)

    # ------------------------------------------------------------------
    # ST-10: Self-evaluation log
    # ------------------------------------------------------------------
    print("[ST-10] Session log...")
    write_session_log_entry(
        session_id=session_id,
        topic=topic,
        depth_level=depth_level,
        quality_metrics={
            "researchers_completed": len(results) - len(session.researchers_unavailable),
            "total_sources": len(session.source_registry),
            "tier_1_2_pct": (
                sum(1 for e in session.source_registry if e.get("tier") in ("TIER_1", "TIER_2"))
                / max(len(session.source_registry), 1)
            ),
            "contradictions_found": len(session.contradiction_map),
        },
        kaizen_flags=session.kaizen_flags,
        kg_changes={
            "confirmed_facts_added": session.confirmed_facts_added,
            "disputed_claims_added": session.disputed_claims_added,
        },
        notes=session.session_notes,
        kg_dir=kg_dir,
        failures=session.kg_write_failures,
    )

    return {
        "session_id": session_id,
        "output_file": str(output_file),
        "wiki_page": session.wiki_page_generated,
        "kg_write_failures": session.kg_write_failures,
        "tokens_used": session.total_tokens_used,
        "unavailable": session.researchers_unavailable,
        "status": "ready_for_synthesis",
        "next_step": f"Load {output_file} and run synthesis + contradiction mapping",
    }


def _extract_entities(results) -> list[dict]:
    """
    Heuristic entity extraction from researcher outputs.
    In production: delegate to an LLM call with extract_wiki_entities().
    Here: extract capitalised multi-word phrases as candidate entities.
    """
    import re
    entity_counts: dict[str, int] = {}
    for r in results:
        if r.status != "OK":
            continue
        # Match Title Case phrases (2+ words)
        matches = re.findall(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b", r.content)
        for m in matches:
            entity_counts[m] = entity_counts.get(m, 0) + 1

    # Return top entities, sorted by frequency
    top = sorted(entity_counts.items(), key=lambda x: x[1], reverse=True)[:15]
    return [{"concept": name, "links": [], "count": count} for name, count in top]


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="The Quiet Council — research orchestrator")
    parser.add_argument("--topic", required=True, help="Research topic")
    parser.add_argument("--depth", default="standard",
                        choices=["quick", "standard", "deep", "academic"])
    parser.add_argument("--audience", default="analyst",
                        choices=["analyst", "journalist", "policy_maker",
                                 "technical_specialist", "general_public"])
    parser.add_argument("--constraints", nargs="*", default=[],
                        help="Domain constraints e.g. 'peer-reviewed only' 'UK sources'")
    parser.add_argument("--kg-dir", default="./knowledge-graph")
    parser.add_argument("--wiki-dir", default="./wiki")
    parser.add_argument("--output-dir", default="./output")
    parser.add_argument("--ack", action="store_true",
                        help="Acknowledge cost warning for academic depth")
    args = parser.parse_args()

    result = run(
        topic=args.topic,
        depth_level=args.depth,
        audience=args.audience,
        domain_constraints=args.constraints,
        kg_dir=Path(args.kg_dir),
        wiki_dir=Path(args.wiki_dir),
        output_dir=Path(args.output_dir),
        ack_cost=args.ack,
    )
    print("\n" + json.dumps(result, indent=2))
