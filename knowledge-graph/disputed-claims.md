# Disputed Claims

Part of: the-quiet-council v3.2.1

Active contradictions that haven't been resolved. Checked at ST-6 for every
session that touches the relevant topic. When a session resolves a dispute,
the winning claim moves to confirmed-facts.md and this entry is closed.

A dispute stays open until either:
  a) A session confirms one side with 3+ independent researchers
  b) The topic is declared genuinely contested (no resolution possible) and
     both framings are documented as legitimate competing positions

Don't close disputes prematurely. A dispute that's "resolved" by ignoring one
side isn't resolved — it's suppressed. The Contrarian will find it eventually.

---

## Schema

```yaml
- id:             DISPUTE-NNN
  slug:           topic-slug          # matches topic-index.md
  type:           TYPE_A|B|C|D|E
  priority:       CRITICAL|HIGH|MEDIUM|LOW
  claim_a:
    text:         string
    researcher:   string
    session:      string
    citations:    []
    confidence:   HIGH|MEDIUM|LOW
  claim_b:
    text:         string
    researcher:   string
    session:      string
    citations:    []
    confidence:   HIGH|MEDIUM|LOW
  status:         OPEN|STALE|IRRESOLVABLE
  resolution_note: string
  recommended_query: string
  opened:         date
  last_reviewed:  date
```

---

## Active disputes

*(Empty on first install. Populated by sessions.)*

---

## Closed disputes (resolved)

*(Entries moved here when resolution reached. Claim carried to confirmed-facts.md.)*

*(Empty on first install.)*

---

## Irresolvable disputes (documented competing positions)

*(Entries moved here when expert disagreement is genuine and ongoing with no
clear resolution path. Both positions documented. Neither suppressed.)*

*(Empty on first install.)*

---

## Maintenance notes

- Review STALE entries (not updated in 3+ sessions) — either re-research or
  declare irresolvable
- TYPE_D disputes (Contrarian challenges) should be taken seriously even when
  they're inconvenient; resist the temptation to close them without proper evidence
- TYPE_E disputes take CRITICAL priority in the next session covering that topic
- Irresolvable disputes still matter — they tell users that expert disagreement
  is genuine, which is itself useful information
