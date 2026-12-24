# Sonar API Layer

Part of: the-quiet-council v3.2.1
Load when: constructing, dispatching, or parsing any Perplexity API call.

---

## Context Isolation Model

Each of the 13 agents runs with an isolated context. This is not a preference —
it's architecture. WideSeek-R1's research showed that context accumulation from
prior subtasks degrades agent performance: the agent starts reasoning about the
previous result rather than the current question.

Every agent call is stateless. No shared history. No injected prior findings.
The only shared input is the topic string and domain constraints.

---

## Endpoint

```
POST https://api.perplexity.ai/chat/completions
Authorization: Bearer $PERPLEXITY_API_KEY
Content-Type: application/json
```

---

## Request construction

```python
def build_researcher_request(
    system_prompt: str,
    topic_query: str,
    model: str = "sonar-pro",
    domain_filter: list[str] = None,
    recency_filter: str = None,   # "month" | "week" | "day" | "hour"
    max_tokens: int = 2000,
    temperature: float = 0.3,
    temperature_override: float = None  # from domain-router ST-3b; takes precedence
) -> dict:
    """
    Build a single isolated researcher request.
    Each call is self-contained — no conversation history injected.
    Context isolation is deliberate per WideSeek-R1 architecture.

    temperature_override: if domain-router (ST-3b) set a domain-specific temperature
    for this researcher, pass it here. It overrides the researcher's default.
    """
    effective_temperature = temperature_override if temperature_override is not None else temperature
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": topic_query}
        ],
        "max_tokens": max_tokens,
        "temperature": effective_temperature,
        "return_citations": True,
        "return_related_questions": False
    }
    if domain_filter:
        payload["search_domain_filter"] = domain_filter
    if recency_filter:
        payload["search_recency_filter"] = recency_filter
    return payload
```

---

## Model selection matrix

| depth_level | researcher agents | contrarian | cost profile |
|---|---|---|---|
| `quick` | `sonar` | `sonar-pro` | Low |
| `standard` | `sonar-pro` | `sonar-deep-research` | Medium |
| `deep` | `sonar-pro` | `sonar-deep-research` | Medium-high |
| `academic` | `sonar-deep-research` × 13 | `sonar-deep-research` | HIGH — warn user |

The names above are the aliases in `session.MODEL_MAP`. Perplexity has used both bare names and a
`perplexity/` prefix in different places, and I couldn't confirm which the endpoint you hit expects,
so `session.resolve_model()` lets an environment variable override each one:
`QC_MODEL_SONAR_PRO=perplexity/sonar-pro`. If a first call returns a model error, that is the first thing to try.
`sonar-deep-research` runs long; the 120 second timeout in `dispatch.py` may be too short for it. Raise it if
the contrarian keeps coming back UNAVAILABLE.

> Contrarian always uses `sonar-deep-research` regardless of session depth.
> Adversarial briefs need the deepest search pass. Non-negotiable.

---

## Parallel execution pattern

Conceptually parallel; in practice the implementation determines actual concurrency.
Suggested approach for Python:

```python
import asyncio
import aiohttp

async def dispatch_researcher(
    session: aiohttp.ClientSession,
    payload: dict,
    researcher_name: str,
    api_key: str
) -> dict:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    async with session.post(
        "https://api.perplexity.ai/chat/completions",
        json=payload,
        headers=headers,
        timeout=aiohttp.ClientTimeout(total=120)
    ) as resp:
        resp.raise_for_status()
        data = await resp.json()
        return {"researcher": researcher_name, "raw": data}

async def dispatch_all(payloads: list[tuple], api_key: str) -> list[dict]:
    """
    payloads: list of (researcher_name, payload_dict) tuples
    Returns results in order, failures marked as UNAVAILABLE
    """
    async with aiohttp.ClientSession() as session:
        tasks = [
            dispatch_researcher(session, payload, name, api_key)
            for name, payload in payloads
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    out = []
    for i, result in enumerate(results):
        name = payloads[i][0]
        if isinstance(result, Exception):
            out.append({
                "researcher": name,
                "status": "UNAVAILABLE",
                "error": str(result),
                "raw": None
            })
        else:
            result["status"] = "OK"
            out.append(result)
    return out
```

---

## Response parsing

```python
def parse_researcher_response(raw: dict, researcher_name: str) -> dict:
    choice = raw["choices"][0]["message"]
    content = choice.get("content", "")
    citations = raw.get("citations", [])

    # Assign local [SOURCE_N] tags for this researcher's output
    local_map = {f"[SOURCE_{i+1}]": url for i, url in enumerate(citations)}

    # Heuristic confidence from citation count and model used
    n_citations = len(citations)
    model_used = raw.get("model", "")
    if n_citations >= 5 and "deep-research" in model_used:
        heuristic_confidence = "high"
    elif n_citations >= 3:
        heuristic_confidence = "medium"
    else:
        heuristic_confidence = "low"    # triggers Kaizen flag

    return {
        "researcher": researcher_name,
        "content": content,
        "citations": citations,
        "citation_map": local_map,
        "heuristic_confidence": heuristic_confidence,
        "model": model_used,
        "tokens_used": raw.get("usage", {}).get("total_tokens", 0)
    }
```

---

## Follow-up query pattern (bidirectional information flow)

If Phase ST-6 (contradiction mapping) finds a TYPE_A conflict that needs targeted
clarification, a follow-up query fires before synthesis begins:

```python
def build_followup_request(
    researcher_name: str,
    original_claim: str,
    contradicting_claim: str,
    model: str = "sonar-pro"
) -> dict:
    """
    Targeted disambiguation query. Used when ST-6 finds a resolvable conflict.
    The researcher gets the contradiction and is asked to clarify.
    Context isolation still applies — this is a fresh call, not a continuation.
    """
    system = (
        f"You are {researcher_name}. A contradiction has been identified in your "
        f"research area. Resolve it using current evidence."
    )
    query = (
        f"Claim A: {original_claim}\n"
        f"Claim B: {contradicting_claim}\n\n"
        f"Which is better supported by current evidence? Cite sources."
    )
    return build_researcher_request(system, query, model=model, temperature=0.2)
```

---

## Retry logic

```python
MAX_RETRIES = 3
RETRY_BACKOFF = [2, 5, 10]

async def call_with_retry(session, payload, researcher_name, api_key):
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    for i, wait in enumerate(RETRY_BACKOFF):
        try:
            async with session.post(
                "https://api.perplexity.ai/chat/completions",
                json=payload, headers=headers,
                timeout=aiohttp.ClientTimeout(total=120)
            ) as resp:
                if resp.status == 200:
                    return await resp.json()
                if resp.status == 429:
                    await asyncio.sleep(wait)
                    continue
                resp.raise_for_status()
        except asyncio.TimeoutError:
            if i == len(RETRY_BACKOFF) - 1:
                raise
            await asyncio.sleep(wait)
    raise RuntimeError(f"{researcher_name}: max retries exceeded")
```

---

## Error handling

| Code | Meaning | Action |
|---|---|---|
| 400 | Malformed payload | Log and raise; do not retry |
| 401 | Invalid API key | Surface immediately; halt session |
| 429 | Rate limit | Exponential backoff; note in report |
| 500/503 | Perplexity server error | Retry × 3; mark UNAVAILABLE if all fail |
| Timeout | No response within 120s | Retry × 3; mark UNAVAILABLE |

UNAVAILABLE researchers: synthesis continues with remaining agents. The failure
is named explicitly in the Gaps section. Never silently dropped.

---

## Citation handoff

After parsing, pass all `citation_map` dicts to `subskills/citation-normaliser.md`
for global deduplication and TIER tagging before Phase ST-7.
