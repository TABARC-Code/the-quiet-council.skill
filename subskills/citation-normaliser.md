# Citation Normaliser

Part of: the-quiet-council v3.2.1
Load when: deduplicating and registering citations — Phase ST-5.

---

## Purpose

Thirteen researchers each return citation lists. Many overlap. This subskill
deduplicates, assigns global [SOURCE_N] numbering, applies quality tiers,
and identifies sources that multiple researchers independently found
(a strong signal of importance).

---

## Normalisation procedure

```python
def normalise_citations(all_researcher_outputs: list[dict]) -> dict:
    seen = {}         # clean_url -> global source number
    source_data = {}  # global_num -> {url, tier, researchers: []}
    counter = 1
    researcher_maps = {}

    for result in all_researcher_outputs:
        researcher = result["researcher"]
        local_map = result.get("citation_map", {})
        remap = {}

        for local_tag, url in local_map.items():
            # Canonicalise: lower-case the host only, drop tracking params, fragment and trailing slash
            clean_url = strip_tracking_params(url)

            if clean_url not in seen:
                seen[clean_url] = counter
                source_data[counter] = {
                    "url": url,                           # original case
                    "tier": classify_tier(url),
                    "researchers": [researcher],
                    "convergence_count": 1
                }
                counter += 1
            else:
                n = seen[clean_url]
                if researcher not in source_data[n]["researchers"]:
                    source_data[n]["researchers"].append(researcher)
                    source_data[n]["convergence_count"] += 1

            remap[local_tag] = f"[SOURCE_{seen[clean_url]}]"

        researcher_maps[researcher] = remap

    return {
        "source_data": source_data,
        "lookup": seen,
        "researcher_maps": researcher_maps,
        "convergent_sources": [
            n for n, d in source_data.items()
            if d["convergence_count"] >= 3      # found by 3+ independent researchers
        ]
    }

def strip_tracking_params(url: str) -> str:
    """Drop utm_*, click ids (fbclid, gclid, msclkid...) and exact 'ref'. Keep everything else.
    Host is lower-cased; path and query keep their case. Real code: scripts/normalise.py."""
    import urllib.parse
    parsed = urllib.parse.urlparse(url.strip())
    kept = [(k, v) for k, v in urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
            if not k.lower().startswith("utm_") and k.lower() not in TRACKING_EXACT]
    return urllib.parse.urlunparse(parsed._replace(
        netloc=parsed.netloc.lower(), path=parsed.path.rstrip("/"),
        query=urllib.parse.urlencode(kept), fragment=""))
```

---

## Source quality tiers

```python
def classify_tier(url: str) -> str:
    """
    Classify source authority. Used in confidence dashboard caveats.
    Conservative: when in doubt, go lower.
    """
    tier1_domains = [
        "arxiv.org", "pubmed.ncbi.nlm.nih.gov", "jstor.org", "nature.com",
        "science.org", "sciencedirect.com", "springer.com", "wiley.com",
        "thelancet.com", "bmj.com", "nejm.org", "jamanetwork.com",
        ".ac.uk", ".edu", "nih.gov", "who.int", "gov.uk", "europa.eu",
        "ons.gov.uk", "parliament.uk"
    ]
    tier2_domains = [
        "bbc.co.uk", "bbc.com", "reuters.com", "apnews.com", "ft.com",
        "economist.com", "theguardian.com", "thetimes.co.uk", "telegraph.co.uk",
        "nytimes.com", "washingtonpost.com", "bloomberg.com", "wsj.com",
        "statista.com", "ourworldindata.org"
    ]
    tier3_domains = []   # everything else with a credible domain

    host = hostname_of(url)               # tier is decided on the host, never on the whole URL
    def hit(d):                           # "nature.com" matches www.nature.com, not notnature.com;
        return host.endswith(d) if d.startswith(".") else host == d or host.endswith("." + d)
    if any(hit(d) for d in tier1_domains):
        return "TIER_1"
    if any(hit(d) for d in tier2_domains):
        return "TIER_2"
    # Social media, forums, newsletters: weakest tier
    low_signals = ["reddit.com", "twitter.com", "x.com", "facebook.com",
                   "medium.com", "substack.com", "quora.com"]
    if any(hit(d) for d in low_signals):
        return "TIER_4"
    return "TIER_3"                       # wikipedia, unknown domains, blogs: entry points, not primary sources
```

---

## Convergent source flagging

Sources found independently by 3+ researchers are convergent. They're flagged
in the synthesis as high-signal evidence — the fact that multiple differently-
briefed agents found the same source suggests it's load-bearing in this topic.

```yaml
convergent_sources:
  - id: 7
    url: "https://pubmed.ncbi.nlm.nih.gov/..."
    tier: TIER_1
    found_by: ["The Scientist", "The Psychologist", "The Contrarian"]
    convergence_count: 3
    note: "Independently retrieved by 3 agents — treat as key source"
```

---

## Content remap

After normalisation, update each researcher's content string:

```python
def remap_content(content: str, remap: dict) -> str:
    for local_tag, global_tag in sorted(remap.items(), key=lambda x: len(x[0]), reverse=True):
        content = content.replace(local_tag, global_tag)
    return content
```

Sort by length descending to avoid partial-replacement collisions
(e.g. `[SOURCE_10]` must not match `[SOURCE_1]0`).

---

## Output

```yaml
source_registry:
  - id: 1
    url: "https://..."
    tier: TIER_1
    found_by: ["The Scientist"]
    convergence_count: 1
  - id: 7
    url: "https://..."
    tier: TIER_1
    found_by: ["The Scientist", "The Psychologist", "The Contrarian"]
    convergence_count: 3
    is_convergent: true

summary:
  total_sources: 47
  tier_1_count: 12
  tier_2_count: 18
  tier_3_count: 14
  tier_4_count: 3
  tier_4_warning: true      # surfaces in confidence dashboard
  convergent_sources: 4
  tier_1_2_percentage: 0.638
```

If `tier_1_2_percentage < 0.40` → add caveats note to overall confidence.
If `tier_4_count > 5` → explicit warning in confidence dashboard.
