# Confirmed Facts

Part of: the-quiet-council v3.2.1

Facts confirmed by 3 or more independent researchers in any Council session,
using TIER_1 or TIER_2 sources. These are load-bearing — they get injected as
prior knowledge in future sessions on the same or related topics, reducing
redundant searching.

Threshold: 3+ researchers, independently, with credible citations.
One researcher with three citations doesn't count. Three researchers is the bar.

When a DISPUTED claim is resolved here, cross-reference and remove it from
disputed-claims.md. When a fact here is contradicted by new session evidence
(TYPE_E), it moves to a FLAG_FOR_RECONFIRMATION state — don't delete it, investigate.

---

## Schema

```yaml
- id:             FACT-NNN
  slug:           topic-slug          # matches topic-index.md
  claim:          string              # the confirmed fact, stated precisely
  confirmed_by:   []                  # researcher names
  sessions:       []                  # session IDs
  citations:      []                  # [SOURCE_N] refs → source registry
  confidence:     HIGH|MEDIUM
  temporal_scope: string              # e.g. "as of 2024", "historically stable"
  status:         CONFIRMED|FLAG_FOR_RECONFIRMATION
  notes:          string
```

---

## Confirmed facts

*(Empty on first install. Populated by sessions.)*

---

## Reconfirmation queue

*(Entries moved here when a TYPE_E contradiction flags a prior confirmed fact as
potentially stale. A future session targeting this topic should attempt resolution.)*

*(Empty on first install.)*

---

## Maintenance notes

- A fact in CONFIRMED state is trusted. Don't re-search it unless TYPE_E fires.
- A fact in FLAG_FOR_RECONFIRMATION is suspect. Flag it in ST-2 as uncertain
  prior knowledge; don't inject it as established ground until re-confirmed.
- If a fact has been FLAG_FOR_RECONFIRMATION for 3+ sessions without resolution,
  move it to disputed-claims.md and treat it as an active dispute.
- Temporal scope matters. 'X is true as of 2022' is not the same claim as 'X is true.'
  Be precise about when facts were established.
