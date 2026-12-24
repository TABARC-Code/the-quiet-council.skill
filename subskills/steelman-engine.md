# Steelman Engine

Part of: the-quiet-council v3.2.1
Load when: Phase ST-6b — before logging a contradiction to the map.
New in: v3.0.0 (Kaizen pass 6)

---

## Purpose

The Contrarian challenges a mainstream finding. A dozen heads nod because they
all agree. We log the contradiction and move on.

That's wrong. A contradiction that hasn't been steelmanned isn't a finding —
it's a first draft. Before a TYPE_D (or any other type) contradiction is committed
to the map, the best-possible case for the challenged position should be constructed
and tested. If the steelman survives the Contrarian's evidence, the mainstream
position is stronger than we thought. If it doesn't, the Contrarian was right and
the contradiction is real.

This isn't a defence mechanism for the majority. It's epistemic discipline.

---

## When to run

Run after contradiction detection (ST-6), before writing the contradiction map.
Required for:
- All TYPE_D contradictions (Contrarian challenges)
- Any TYPE_A contradiction rated HIGH vs HIGH confidence

Optional but recommended for:
- TYPE_A contradictions rated MEDIUM vs MEDIUM or higher
- Any contradiction in a topic where the stakes of getting it wrong are high

Skip for:
- TYPE_C (framing conflicts) — both framings are legitimate; steelmanning one
  doesn't resolve the framing difference
- TYPE_B (definitional) — route to The Philosopher instead
- LOW vs LOW confidence contradictions — not worth the cost

---

## Steelman procedure

```
Step 1. Identify the claim under challenge.
        Write it out precisely. Not the researcher's phrasing — the underlying claim.
        "Claim: [X] causes [Y] under [conditions]"

Step 2. Find the strongest version of that claim.
        Not the researcher's evidence. The best evidence that exists for that position.
        If the researcher found 3 sources, are there 5 better ones?
        Has the claim been replicated? Meta-analysed? Institutionally endorsed?

Step 3. State the steelman:
        "The best case for [claim] is: [evidence, methodology, credibility of sources]"

Step 4. Run the Contrarian's evidence against the steelman.
        Does the Contrarian's cited evidence actually defeat the steelman version?
        Or does it only defeat the researcher's weaker framing?

Step 5. Assign steelman outcome:
          SURVIVES    — Contrarian's evidence doesn't defeat the steelman; mainstream
                        position is stronger than the contradiction implies; lower the
                        contradiction priority accordingly
          WEAKENED    — Steelman holds partially; Contrarian raised a genuine limitation
                        but didn't defeat the core claim; flag the limitation explicitly
          DEFEATED    — Contrarian's evidence defeats even the best case for the claim;
                        the contradiction is real and high priority; mark CONFIRMED DISPUTE

Step 6. Write the steelman note into the contradiction map entry.
        Every TYPE_D contradiction in the map should have a steelman field.
```

---

## Steelman note format

```yaml
steelman:
  claim:        string                   # the claim under challenge, stated precisely
  best_case:    string                   # the strongest version of the claim + evidence
  citations:    []                       # sources supporting the steelman (may differ from
                                         # the researcher's original sources)
  outcome:      SURVIVES|WEAKENED|DEFEATED
  outcome_note: string                   # brief explanation of why
  priority_adjustment: RAISE|MAINTAIN|LOWER  # adjust contradiction priority based on outcome
```

---

## Feedback

SURVIVES → lower contradiction priority; note in synthesis that the mainstream
           position is well-evidenced even under adversarial pressure
WEAKENED → maintain priority; add the limitation as an explicit caveat in synthesis
DEFEATED → raise priority to CRITICAL; Contrarian was right; mainstream finding
           should not be presented as HIGH confidence in synthesis

---

## What this prevents

Without steelmanning, the Council can produce a contradiction map where the Contrarian
is right by default — because no-one built the best defence of the challenged claim
before writing up the dispute. That's not adversarial research. That's a coin toss
dressed up as analysis.

The steelman ensures the Contrarian earns their wins.
