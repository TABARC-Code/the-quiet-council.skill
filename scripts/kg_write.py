"""
kg_write.py — The Quiet Council v3.2.1
All knowledge graph filesystem writes for ST-7.
Confirmed facts, disputed claims, topic index updates, wiki page generation.
Append-only. Never overwrites. Failures logged, never raised.

Author: TABARC-Code
Part of: the-quiet-council skill
"""

from __future__ import annotations

import datetime
import json
import re
import sys
from pathlib import Path
from string import Template


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _today() -> str:
    return datetime.date.today().isoformat()


def _slug(text: str) -> str:
    """Convert topic string to a filesystem-safe slug."""
    slug = text.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug)
    return slug[:80]


def _append(path: Path, content: str, failures: list) -> bool:
    """Append content to path. Log failures without raising."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(content)
        return True
    except Exception as e:
        failures.append(f"{path}: {e}")
        return False


# ---------------------------------------------------------------------------
# Confirmed facts
# ---------------------------------------------------------------------------

def write_confirmed_fact(
    fact: dict,
    topic_slug: str,
    kg_dir: Path,
    failures: list,
) -> bool:
    """
    Append a confirmed fact to knowledge-graph/confirmed-facts.md.
    fact dict: {id, claim, confirmed_by, sessions, citations, confidence,
                temporal_scope, notes}
    """
    lines = [
        f"\n## {topic_slug}\n\n" if not _section_exists(kg_dir / "confirmed-facts.md", topic_slug) else "",
        f"- **{fact.get('id', 'FACT-XXX')}** {fact.get('claim', '')}\n",
        f"  - Confirmed by: {', '.join(fact.get('confirmed_by', []))}\n",
        f"  - Session: {', '.join(fact.get('sessions', []))}\n",
        f"  - Confidence: {fact.get('confidence', 'HIGH')}\n",
        f"  - Established: {fact.get('established') or _today()}\n",
    ]
    if fact.get("temporal_scope"):
        lines.append(f"  - Temporal scope: {fact['temporal_scope']}\n")
    if fact.get("notes"):
        lines.append(f"  - Notes: {fact['notes']}\n")
    lines.append("\n")

    return _append(kg_dir / "confirmed-facts.md", "".join(lines), failures)


# ---------------------------------------------------------------------------
# Disputed claims
# ---------------------------------------------------------------------------

def write_disputed_claim(
    dispute: dict,
    topic_slug: str,
    kg_dir: Path,
    failures: list,
) -> bool:
    """
    Append a disputed claim to knowledge-graph/disputed-claims.md.
    dispute dict: {id, type, priority, claim_a, claim_b,
                   resolution_status, resolution_note, recommended_query}
    """
    ca = dispute.get("claim_a", {})
    cb = dispute.get("claim_b", {})

    heading = "" if _section_exists(kg_dir / "disputed-claims.md", topic_slug) else f"\n## {topic_slug}\n\n"
    block = heading + (
        f"### {dispute.get('id', 'DISPUTE-XXX')} [{dispute.get('type', 'TYPE_A')}] — {dispute.get('priority', 'HIGH')}\n"
        f"- **Claim A:** {ca.get('text', '')} — {ca.get('researcher', '')}, session {ca.get('session', '')}\n"
        f"- **Claim B:** {cb.get('text', '')} — {cb.get('researcher', '')}, session {cb.get('session', '')}\n"
        f"- **Status:** {dispute.get('resolution_status', 'NEEDS_MORE')}\n"
        f"- **Resolution note:** {dispute.get('resolution_note', '')}\n"
        f"- **Recommended query:** \"{dispute.get('recommended_query', '')}\"\n"
        f"- **Last reviewed:** {_today()}\n\n"
    )
    return _append(kg_dir / "disputed-claims.md", block, failures)


# ---------------------------------------------------------------------------
# Topic index
# ---------------------------------------------------------------------------

def update_topic_index(
    topic: str,
    session_id: str,
    key_entities: list[str],
    confirmed_count: int,
    dispute_count: int,
    confidence: str,
    kg_dir: Path,
    failures: list,
) -> bool:
    """
    Append or update a topic entry in knowledge-graph/topic-index.md.
    New entries are appended; existing entries are not modified in-place
    (append-only constraint — review manually if needed).
    """
    slug = _slug(topic)
    block = (
        f"\n## {slug}\n"
        f"- Display: {topic}\n"
        f"- Sessions: [{session_id}]\n"
        f"- Last updated: {_today()}\n"
        f"- Overall confidence: {confidence}\n"
        f"- Confirmed facts: {confirmed_count}\n"
        f"- Active disputes: {dispute_count}\n"
        f"- Key entities: {', '.join(f'[[{e}]]' for e in key_entities)}\n"
        f"- See: wiki/{slug}.md\n\n"
    )
    return _append(kg_dir / "topic-index.md", block, failures)


# ---------------------------------------------------------------------------
# Session log
# ---------------------------------------------------------------------------

def write_session_log_entry(
    session_id: str,
    topic: str,
    depth_level: str,
    quality_metrics: dict,
    kaizen_flags: list,
    kg_changes: dict,
    notes: str,
    kg_dir: Path,
    failures: list,
) -> bool:
    """Append a session log entry to knowledge-graph/session-log.md."""
    block = (
        f"\n## {session_id}\n"
        f"- Date: {_today()}\n"
        f"- Topic: {topic}\n"
        f"- Depth: {depth_level}\n"
        f"- Researchers completed: {quality_metrics.get('researchers_completed', 0)}/13\n"
        f"- Total sources: {quality_metrics.get('total_sources', 0)}\n"
        f"- TIER 1/2 pct: {quality_metrics.get('tier_1_2_pct', 0):.1%}\n"
        f"- Contradictions found: {quality_metrics.get('contradictions_found', 0)}\n"
        f"- KG confirmed facts added: {kg_changes.get('confirmed_facts_added', 0)}\n"
        f"- KG disputed claims added: {kg_changes.get('disputed_claims_added', 0)}\n"
        f"- Kaizen flags: {', '.join(f['type'] for f in kaizen_flags) or 'none'}\n"
        f"- Notes: {notes or '—'}\n\n"
    )
    return _append(kg_dir / "session-log.md", block, failures)


# ---------------------------------------------------------------------------
# Wiki page generation
# ---------------------------------------------------------------------------

def generate_wiki_page(
    topic: str,
    session_id: str,
    executive_summary: str,
    key_entities: list[dict],       # [{concept, links}]
    confirmed_facts: list[str],
    active_disputes: list[str],
    recommended_queries: list[str],
    template_path: Path,
    wiki_dir: Path,
    failures: list,
) -> str:
    """
    Generate a per-topic wiki page from wiki/_template.md.
    Returns the path of the generated file, or "" on failure.
    """
    slug = _slug(topic)
    output_path = wiki_dir / f"{slug}.md"

    try:
        template_text = template_path.read_text(encoding="utf-8")
    except Exception as e:
        failures.append(f"template read: {e}")
        return ""

    # Build spider trail
    trail_lines = []
    for entity in key_entities[:10]:
        concept = entity.get("concept", "")
        links = ", ".join(f"[[{l}]]" for l in entity.get("links", [])[:5])
        trail_lines.append(f"- [[{concept}]] → related: {links}")
    trail = "\n".join(trail_lines) if trail_lines else "*(none yet)*"

    # Build confirmed facts section
    facts_section = "\n".join(f"- {f}" for f in confirmed_facts) or "*(none confirmed yet)*"

    # Build disputes section
    disputes_section = "\n".join(f"- {d}" for d in active_disputes) or "*(no active disputes)*"

    # Build queries section
    queries_section = "\n".join(f"{i+1}. \"{q}\"" for i, q in enumerate(recommended_queries)) or "*(none)*"

    # Simple template substitution — replace placeholder blocks
    content = template_text
    content = content.replace("{Topic Display Name}", topic)
    content = content.replace("{One paragraph", executive_summary)
    content = content.replace("executive summary.}", "")
    content = content.replace(
        "- [[{Entity 1}]] — {one-line context}\n"
        "- [[{Entity 2}]] — {one-line context}\n"
        "- [[{Entity 3}]] — {one-line context}",
        trail
    )
    content = content.replace(
        "*If empty: no facts have yet reached the 3-researcher confirmation threshold.*",
        facts_section
    )
    content = content.replace(
        "*If empty: no active disputes for this topic.*",
        disputes_section
    )
    content = content.replace(
        "| {session-id} | {date} | {level} | {N}/13 | {N} | {level} |",
        f"| {session_id} | {_today()} | — | — | — | — |"
    )
    content = content.replace(
        '1. "{query}" — targets {gap/dispute ref}',
        queries_section
    )

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")
        return str(output_path)
    except Exception as e:
        failures.append(f"wiki write: {e}")
        return ""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _section_exists(path: Path, section_header: str) -> bool:
    """Check whether a section heading already exists in the file."""
    if not path.exists():
        return False
    return any(line.strip() == f"## {section_header}"
               for line in path.read_text(encoding="utf-8").splitlines())


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Quiet Council — KG writes")
    parser.add_argument("--operation", required=True,
                        choices=["confirmed-fact", "disputed-claim",
                                 "topic-index", "session-log", "wiki-page"])
    parser.add_argument("--data-file", required=True, help="JSON input data")
    parser.add_argument("--kg-dir", default="./knowledge-graph")
    parser.add_argument("--wiki-dir", default="./wiki")
    parser.add_argument("--template", default="./wiki/_template.md")
    args = parser.parse_args()

    kg_dir = Path(args.kg_dir)
    wiki_dir = Path(args.wiki_dir)
    data = json.loads(Path(args.data_file).read_text())
    failures: list = []

    if args.operation == "wiki-page":
        result = generate_wiki_page(
            topic=data["topic"],
            session_id=data["session_id"],
            executive_summary=data.get("executive_summary", ""),
            key_entities=data.get("key_entities", []),
            confirmed_facts=data.get("confirmed_facts", []),
            active_disputes=data.get("active_disputes", []),
            recommended_queries=data.get("recommended_queries", []),
            template_path=Path(args.template),
            wiki_dir=wiki_dir,
            failures=failures,
        )
        print(json.dumps({"wiki_page": result, "failures": failures}))
    else:
        print(json.dumps({"failures": failures, "note": f"Use --operation for {args.operation}"}))
