"""
kg_read.py — The Quiet Council v3.1.0
Read the knowledge graph back for ST-2: parse confirmed-facts.md into dicts,
pick the facts relevant to a topic, and hand out the next fact id.

Author: TABARC-Code
Part of: the-quiet-council skill
"""

from __future__ import annotations

import json
import re
from pathlib import Path

_STOP = {"the", "a", "an", "of", "and", "or", "to", "in", "on", "for", "is", "are", "how", "what", "why",
         "should", "be", "do", "does", "with", "by", "at", "as", "it", "its", "this", "that"}

_FIELDS = {
    "confirmed by": ("confirmed_by", True),
    "session": ("sessions", True),
    "confidence": ("confidence", False),
    "temporal scope": ("temporal_scope", False),
    "established": ("established", False),
    "notes": ("notes", False),
}


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in _STOP and len(w) > 2}


def load_confirmed_facts(path: Path) -> list[dict]:
    """Parse confirmed-facts.md. Unreadable or missing file gives an empty list."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError:
        return []
    facts: list[dict] = []
    topic = ""
    current: dict | None = None
    for line in text.splitlines():
        m = re.match(r"^## (.+?)\s*$", line)
        if m:
            topic, current = m.group(1), None
            continue
        m = re.match(r"^- \*\*(FACT-[\w-]+)\*\*\s*(.*)$", line)
        if m:
            current = {"id": m.group(1), "claim": m.group(2).strip(), "topic": topic}
            facts.append(current)
            continue
        m = re.match(r"^\s+- ([A-Za-z ]+):\s*(.*)$", line)
        if m and current is not None and m.group(1).strip().lower() in _FIELDS:
            key, is_list = _FIELDS[m.group(1).strip().lower()]
            value = m.group(2).strip()
            current[key] = [v.strip() for v in value.split(",") if v.strip()] if is_list else value
    return facts


def relevant(facts: list[dict], topic: str, minimum: int = 1, limit: int = 8) -> list[dict]:
    """Facts sharing at least `minimum` meaningful words with the topic, best overlap first."""
    want = _words(topic)
    scored = []
    for f in facts:
        have = _words(f.get("claim", "")) | _words(f.get("topic", ""))
        overlap = len(want & have)
        if overlap >= minimum:
            scored.append((overlap, f))
    scored.sort(key=lambda t: -t[0])
    return [f for _, f in scored[:limit]]


def next_fact_id(path: Path) -> str:
    """FACT-NNN one past the highest id on file."""
    highest = 0
    for f in load_confirmed_facts(path):
        m = re.match(r"FACT-(\d+)$", f["id"])
        if m:
            highest = max(highest, int(m.group(1)))
    return f"FACT-{highest + 1:03d}"


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Quiet Council — read confirmed facts")
    parser.add_argument("--kg-dir", default="./knowledge-graph")
    parser.add_argument("--topic", default="")
    args = parser.parse_args()
    facts = load_confirmed_facts(Path(args.kg_dir) / "confirmed-facts.md")
    print(json.dumps(relevant(facts, args.topic) if args.topic else facts, indent=2))
