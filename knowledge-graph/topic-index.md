# Topic Index

Part of: the-quiet-council v3.2.1
Checked at ST-2 before any Sonar call is fired.

Purpose: maps research topics to their session history, key entities, confidence
level, and wiki pages. If a topic (or close synonym) appears here, the session
starts materially ahead — not from scratch.

Synonym matching is fuzzy. 'Screen time children' and 'children digital device use'
should map to the same entry. Use the slug field as the canonical identifier.

---

## Schema

```yaml
- slug:               string          # canonical topic identifier, kebab-case
  display:            string          # human-readable topic name
  synonyms:           []              # alternative phrasings that map here
  sessions:           []              # session IDs that covered this topic
  last_updated:       date
  overall_confidence: HIGH|MEDIUM|LOW
  confirmed_facts:    N               # count in confirmed-facts.md
  active_disputes:    N               # count in disputed-claims.md
  key_entities:       []              # [[wikilinks]] to main concepts
  wiki_page:          string          # path to wiki/[slug].md
  notes:              string          # any caveats about coverage
```

---

## Index

*(Empty on first install. Populated by sessions.)*

---

## How ST-2 uses this file

```
1. Normalise incoming topic string (lowercase, strip punctuation)
2. Check slug list for exact match
3. If no exact match: check synonyms list
4. If still no match: fuzzy-match display names (edit distance <= 2 words)
5. If match found:
     a. Load confirmed_facts count and key_entities
     b. Fetch relevant entries from confirmed-facts.md
     c. Inject as {PRIOR_KNOWLEDGE} into researcher prompts
     d. Flag any active_disputes for the contradiction engine to watch
     e. Reduce search scope: skip queries that confirmed facts already answer
        at HIGH confidence
6. If no match: initialise new entry for this topic; set all counts to 0
7. After session completes: update this entry with new session ID,
   updated counts, and any new key_entities
```

The goal: 20%+ reduction in redundant Sonar calls on repeat or related topics.
If the graph isn't achieving that after 5+ sessions on similar topics, flag it
in the session-log as a KG_NOT_QUERIED event and review the ST-2 matching logic.

---

## Maintenance

- Entries are created automatically by sessions
- Slug collisions: check before writing; merge if topic is genuinely the same
- Annual review: entries with no sessions in 12 months and LOW confidence
  should be flagged for archiving or re-research
- Do not manually edit session-generated entries without logging the change
