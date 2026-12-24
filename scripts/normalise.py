"""
normalise.py — The Quiet Council v3.2.1
Citation deduplication, global [SOURCE_N] numbering, TIER tagging,
convergence flagging for ST-5.

Author: TABARC-Code
Part of: the-quiet-council skill
"""

from __future__ import annotations

import json
import re
import sys
import urllib.parse
from pathlib import Path


TIER_1_DOMAINS = [
    "arxiv.org", "pubmed.ncbi.nlm.nih.gov", "jstor.org", "nature.com",
    "science.org", "sciencedirect.com", "springer.com", "wiley.com",
    "thelancet.com", "bmj.com", "nejm.org", "jamanetwork.com",
    ".ac.uk", ".edu", "nih.gov", "who.int", "gov.uk", "europa.eu",
    "ons.gov.uk", "parliament.uk",
]

TIER_2_DOMAINS = [
    "bbc.co.uk", "bbc.com", "reuters.com", "apnews.com", "ft.com",
    "economist.com", "theguardian.com", "thetimes.co.uk", "telegraph.co.uk",
    "nytimes.com", "washingtonpost.com", "bloomberg.com", "wsj.com",
    "statista.com", "ourworldindata.org",
]

LOW_SIGNALS = [
    "reddit.com", "twitter.com", "x.com", "facebook.com",
    "medium.com", "substack.com", "quora.com",
]


def _host(url: str) -> str:
    """Lower-case host without port or credentials; empty if there isn't one."""
    parsed = urllib.parse.urlparse(url.strip() if "//" in url else "//" + url.strip())
    return (parsed.hostname or "").lower()


def _host_matches(host: str, domain: str) -> bool:
    """'nature.com' matches nature.com and www.nature.com, never notnature.com.
    A leading dot ('.edu', '.ac.uk') means any host ending that way."""
    if domain.startswith("."):
        return host.endswith(domain)
    return host == domain or host.endswith("." + domain)


def classify_tier(url: str) -> str:
    """Classify source authority from the host only. Conservative: unknown is TIER_3."""
    host = _host(url)
    if not host:
        return "TIER_3"
    for d in TIER_1_DOMAINS:
        if _host_matches(host, d):
            return "TIER_1"
    for d in TIER_2_DOMAINS:
        if _host_matches(host, d):
            return "TIER_2"
    for d in LOW_SIGNALS:
        if _host_matches(host, d):
            return "TIER_4"
    return "TIER_3"


TRACKING_EXACT = {"fbclid", "gclid", "msclkid", "dclid", "igshid", "mc_cid", "mc_eid", "ref", "ref_src", "ref_url"}


def strip_tracking_params(url: str) -> str:
    """
    Remove utm_* and click-id parameters, drop the fragment and trailing slash,
    lower-case the host. Path and remaining query keep their case.
    """
    parsed = urllib.parse.urlparse(url.strip())
    params = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    kept = [(k, v) for k, v in params
            if not k.lower().startswith("utm_") and k.lower() not in TRACKING_EXACT]
    netloc = parsed.netloc.lower()
    path = parsed.path.rstrip("/")
    return urllib.parse.urlunparse(parsed._replace(
        netloc=netloc, path=path, query=urllib.parse.urlencode(kept), fragment=""))


def normalise_citations(researcher_outputs: list[dict]) -> dict:
    """
    Deduplicate citations across all researcher outputs.
    Assigns global [SOURCE_N] tags. Tags convergent sources (3+ researchers).
    Returns:
      source_data:        {int: {url, tier, found_by, convergence_count}}
      lookup:             {clean_url: global_id}
      researcher_maps:    {researcher: {local_tag: global_tag}}
      convergent_sources: [global_ids where convergence_count >= 3]
    """
    seen: dict[str, int] = {}          # clean_url -> global id
    source_data: dict[int, dict] = {}
    counter = 1
    researcher_maps: dict[str, dict] = {}

    for output in researcher_outputs:
        researcher = output.get("researcher", "unknown")
        local_map: dict[str, str] = output.get("citation_map", {})
        remap: dict[str, str] = {}

        for local_tag, url in local_map.items():
            clean = strip_tracking_params(url)
            if not clean:
                continue

            if clean not in seen:
                seen[clean] = counter
                source_data[counter] = {
                    "id": counter,
                    "url": url,
                    "tier": classify_tier(url),
                    "found_by": [researcher],
                    "convergence_count": 1,
                    "convergent": False,
                }
                counter += 1
            else:
                n = seen[clean]
                if researcher not in source_data[n]["found_by"]:
                    source_data[n]["found_by"].append(researcher)
                    source_data[n]["convergence_count"] += 1

            remap[local_tag] = f"[SOURCE_{seen[clean]}]"

        researcher_maps[researcher] = remap

    # Flag convergent sources
    convergent = []
    for n, data in source_data.items():
        if data["convergence_count"] >= 3:
            data["convergent"] = True
            convergent.append(n)

    return {
        "source_data": source_data,
        "lookup": seen,
        "researcher_maps": researcher_maps,
        "convergent_sources": convergent,
        "summary": {
            "total": len(source_data),
            "tier_1": sum(1 for d in source_data.values() if d["tier"] == "TIER_1"),
            "tier_2": sum(1 for d in source_data.values() if d["tier"] == "TIER_2"),
            "tier_3": sum(1 for d in source_data.values() if d["tier"] == "TIER_3"),
            "tier_4": sum(1 for d in source_data.values() if d["tier"] == "TIER_4"),
            "convergent": len(convergent),
        },
    }


def remap_content(content: str, remap: dict[str, str]) -> str:
    """
    Replace local [SOURCE_N] tags in content with global tags.
    Sort descending by key length to avoid partial matches
    (e.g. [SOURCE_10] must not become [SOURCE_1]0).
    """
    for local_tag, global_tag in sorted(remap.items(), key=lambda x: len(x[0]), reverse=True):
        content = content.replace(local_tag, global_tag)
    return content


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Quiet Council — citation normalisation")
    parser.add_argument("--outputs-file", required=True,
                        help="JSON file of researcher outputs from dispatch.py")
    parser.add_argument("--result-file", required=True,
                        help="JSON file to write normalisation results to")
    args = parser.parse_args()

    outputs = json.loads(Path(args.outputs_file).read_text())
    result = normalise_citations(outputs)
    Path(args.result_file).write_text(json.dumps(result, indent=2), encoding="utf-8")

    s = result["summary"]
    print(json.dumps({
        "total_sources": s["total"],
        "tier_1_2_pct": round((s["tier_1"] + s["tier_2"]) / max(s["total"], 1), 3),
        "convergent": s["convergent"],
        "tier_4_warning": s["tier_4"] > 5,
    }))
