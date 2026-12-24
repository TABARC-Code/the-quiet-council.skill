"""
dispatch.py — The Quiet Council v3.2.1
Async Perplexity Sonar API dispatch for all 13 research agents.
Handles request construction, parallel firing, retry, and response parsing.

Author: TABARC-Code
Part of: the-quiet-council skill
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
from typing import Optional

try:
    import aiohttp
except ImportError:
    print("aiohttp not found. Run: pip install aiohttp", file=sys.stderr)
    sys.exit(1)

from session import MODEL_MAP, ResearcherOutput, SessionData, resolve_model, save_session_state  # noqa: F401
from pathlib import Path

MAX_RETRIES = 3
RETRY_BACKOFF = [2, 5, 10]
SONAR_ENDPOINT = "https://api.perplexity.ai/chat/completions"



# ---------------------------------------------------------------------------
# Request construction
# ---------------------------------------------------------------------------

def build_researcher_request(
    system_prompt: str,
    topic_query: str,
    model: str = "sonar-pro",
    domain_filter: Optional[list] = None,
    recency_filter: Optional[str] = None,
    max_tokens: int = 2000,
    temperature: float = 0.3,
    temperature_override: Optional[float] = None,
) -> dict:
    """
    Build a single isolated researcher request.
    temperature_override from domain-router takes precedence over default.
    Context isolation: stateless, no conversation history injected.
    """
    effective_temp = temperature_override if temperature_override is not None else temperature
    payload = {
        "model": resolve_model(model),
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": topic_query},
        ],
        "max_tokens": max_tokens,
        "temperature": effective_temp,
        "return_citations": True,
        "return_related_questions": False,
    }
    if domain_filter:
        payload["search_domain_filter"] = domain_filter
    if recency_filter:
        payload["search_recency_filter"] = recency_filter
    return payload


def build_followup_request(
    researcher_name: str,
    original_claim: str,
    contradicting_claim: str,
    model: str = "sonar-pro",
) -> dict:
    """
    Targeted disambiguation query fired by ST-6 when a HIGH vs HIGH TYPE_A
    conflict needs resolution before synthesis locks in.
    """
    system = (
        f"You are {researcher_name}. A contradiction has been identified in your "
        "research area. Resolve it using current evidence and cite your sources."
    )
    query = (
        f"Claim A: {original_claim}\n"
        f"Claim B: {contradicting_claim}\n\n"
        "Which is better supported by current evidence? Cite sources."
    )
    return build_researcher_request(system, query, model=model, temperature=0.2)


# ---------------------------------------------------------------------------
# Response parsing
# ---------------------------------------------------------------------------

def parse_researcher_response(raw: dict, researcher_name: str) -> ResearcherOutput:
    """
    Extract content and citations from a Sonar API response.
    Assigns local [SOURCE_N] tags for this researcher's citations.
    Heuristic confidence from citation count and model.
    """
    try:
        choice = raw["choices"][0]["message"]
        content = choice.get("content", "")
        citations = raw.get("citations", [])
    except (KeyError, IndexError) as e:
        return ResearcherOutput(
            researcher=researcher_name,
            lens="",
            status="UNAVAILABLE",
            error=f"Parse error: {e}",
        )

    local_map = {f"[SOURCE_{i + 1}]": url for i, url in enumerate(citations)}
    model_used = raw.get("model", "")
    n = len(citations)

    if n >= 5 and "deep-research" in model_used:
        confidence = "high"
    elif n >= 3:
        confidence = "medium"
    else:
        confidence = "low"

    return ResearcherOutput(
        researcher=researcher_name,
        lens="",                    # populated by orchestrator from researcher registry
        status="OK",
        content=content,
        citations=citations,
        citation_map=local_map,
        heuristic_confidence=confidence,
        model=model_used,
        tokens_used=raw.get("usage", {}).get("total_tokens", 0),
    )


# ---------------------------------------------------------------------------
# Async dispatch
# ---------------------------------------------------------------------------

async def _call_one(
    http: aiohttp.ClientSession,
    payload: dict,
    researcher_name: str,
    api_key: str,
) -> ResearcherOutput:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    last_error = None
    for i, wait in enumerate(RETRY_BACKOFF):
        try:
            async with http.post(
                SONAR_ENDPOINT,
                json=payload,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=120),
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return parse_researcher_response(data, researcher_name)
                if resp.status == 429:
                    await asyncio.sleep(wait)
                    continue
                text = await resp.text()
                last_error = f"HTTP {resp.status}: {text[:200]}"
                if resp.status == 401:
                    break   # Don't retry auth errors
        except asyncio.TimeoutError:
            last_error = "Timeout after 120s"
            if i < len(RETRY_BACKOFF) - 1:
                await asyncio.sleep(wait)
        except Exception as e:
            last_error = str(e)
            if i < len(RETRY_BACKOFF) - 1:
                await asyncio.sleep(wait)

    return ResearcherOutput(
        researcher=researcher_name,
        lens="",
        status="UNAVAILABLE",
        error=last_error or "Max retries exceeded",
    )


async def dispatch_all(
    payloads: list[tuple[str, dict]],
    api_key: str,
) -> list[ResearcherOutput]:
    """
    Fire all researcher payloads concurrently.
    payloads: list of (researcher_name, payload_dict)
    Returns results in same order. Failed agents marked UNAVAILABLE — never dropped.
    """
    async with aiohttp.ClientSession() as http:
        tasks = [_call_one(http, p, name, api_key) for name, p in payloads]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    outputs = []
    for i, result in enumerate(results):
        name = payloads[i][0]
        if isinstance(result, Exception):
            outputs.append(ResearcherOutput(
                researcher=name, lens="", status="UNAVAILABLE", error=str(result)
            ))
        else:
            outputs.append(result)
    return outputs


def run_dispatch(payloads: list[tuple[str, dict]], api_key: str) -> list[ResearcherOutput]:
    """Synchronous wrapper for environments without a running event loop."""
    return asyncio.run(dispatch_all(payloads, api_key))


# ---------------------------------------------------------------------------
# CLI — called by SKILL.md at ST-4
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Quiet Council — dispatch agents")
    parser.add_argument("--payloads-file", required=True,
                        help="JSON file containing list of {name, payload} objects")
    parser.add_argument("--output-file", required=True,
                        help="JSON file to write researcher outputs to")
    parser.add_argument("--session-file", required=True,
                        help="Path to the SessionData JSON state file")
    parser.add_argument("--kg-dir", default="./knowledge-graph")
    args = parser.parse_args()

    api_key = os.environ.get("PERPLEXITY_API_KEY", "").strip()
    if not api_key:
        print("FATAL: PERPLEXITY_API_KEY not set", file=sys.stderr)
        sys.exit(1)

    raw_payloads = json.loads(Path(args.payloads_file).read_text())
    payloads = [(p["name"], p["payload"]) for p in raw_payloads]

    results = run_dispatch(payloads, api_key)

    # Write results
    output = [
        {
            "researcher": r.researcher,
            "status": r.status,
            "content": r.content,
            "citations": r.citations,
            "citation_map": r.citation_map,
            "heuristic_confidence": r.heuristic_confidence,
            "model": r.model,
            "tokens_used": r.tokens_used,
            "error": r.error,
        }
        for r in results
    ]
    Path(args.output_file).write_text(json.dumps(output, indent=2), encoding="utf-8")

    unavailable = [r.researcher for r in results if r.status == "UNAVAILABLE"]
    print(json.dumps({
        "dispatched": len(results),
        "ok": len(results) - len(unavailable),
        "unavailable": unavailable,
    }))
