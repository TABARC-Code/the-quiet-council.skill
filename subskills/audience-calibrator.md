# Audience Calibrator

Part of: the-quiet-council v3.2.1
Load when: Phase ST-8a — before synthesis-engine.md begins drafting.
New in: v3.0.0 (Kaizen pass 10)

---

## Purpose

The Council produces one synthesis format. That format — structured sections,
explicit confidence scores, citation tags, contradiction maps — is ideal for
an analyst. It's wrong for a journalist, a policy maker, a technical specialist,
or an executive who needs a decision in three minutes.

The research doesn't change. The evidence doesn't change. How it's written,
what gets foregrounded, what gets condensed, what gets expanded — that changes
with the audience.

This subskill detects or asks for audience persona, then passes a calibration
config to synthesis-engine.md before drafting begins. The synthesis engine
adapts its register, section emphasis, technical depth, and executive summary
style accordingly.

---

## Audience personas

### ANALYST (default)
The person reading this wants the full picture. They'll read everything.
They need to understand the evidence base, not just the conclusions.
Format: full structured report, all sections, confidence scores visible,
        contradiction map prominent, source registry attached.

```yaml
register:        formal_analytical
depth:           full
executive_summary: concise_answer_with_confidence
contradiction_map: prominent
source_registry: attached
confidence_scores: visible_everywhere
technical_terms: retained
sentence_length: varied, medium-long
section_emphasis: all equal
```

### JOURNALIST / WRITER
Needs the story, the angle, the tension, the quotes-worth-quoting.
Not the methodology — the finding. Not the confidence interval — the disputed
claim that makes the piece interesting.
Format: narrative-first; contradiction map rephrased as "experts disagree on X";
        contrarian brief becomes the counterpoint; sources in footnotes not inline.

```yaml
register:        narrative_journalistic
depth:           curated
executive_summary: lede_style_hook_then_nut_graf
contradiction_map: narrative_reframe ("experts are split on...")
source_registry: footnote_style
confidence_scores: translated ("strong evidence", "contested", "preliminary")
technical_terms: defined_on_first_use
sentence_length: short_to_medium
section_emphasis: tension_and_human_angle_foregrounded
route_to:        magazine-writer    # after calibration, route synthesis output here
```

### POLICY MAKER / DECISION MAKER
Needs: what does the evidence say, what's contested, what do I do, what are the risks.
Doesn't need: methodology, citation chains, academic hedging.
Format: executive summary expanded; recommendation section added; risk table;
        all technical nuance in an appendix not the main body.

```yaml
register:        executive_brief
depth:           decision_focused
executive_summary: extended_recommendation_format (who / what / why / risk / next_step)
contradiction_map: reframed_as_risk_table ("if X is true: do A; if Y is true: do B")
source_registry: appendix_only
confidence_scores: translated_to_risk_language ("established", "uncertain", "contested")
technical_terms: avoided_or_glossarised
sentence_length: short
section_emphasis: recommendation_and_risk_foregrounded
additional_section: DECISION_BRIEF (added by audience calibrator)
```

### TECHNICAL SPECIALIST
Knows the domain. Wants the evidence, the methodology, the gaps, the caveats.
Doesn't need the introductory scaffolding or the plain-English confidence translations.
Format: compressed executive summary; methodology prominent; full source registry;
        confidence scores as raw numbers; contradictions technical and precise.

```yaml
register:        technical_specialist
depth:           full_plus_methodology
executive_summary: compressed (findings only; no hand-holding)
contradiction_map: full technical detail; source comparison prominent
source_registry: inline and full
confidence_scores: numerical (0.0-1.0)
technical_terms: retained_and_assumed_known
sentence_length: dense
section_emphasis: evidence_and_methodology_foregrounded
```

### GENERAL PUBLIC
Needs: what does this mean for me, in plain language.
Format: plain English; analogies where helpful; no jargon; no citation tags in body
        (sources in a "Where this comes from" section); confidence translated to
        everyday language; contrarian brief reframed as "some experts disagree, here's why."

```yaml
register:        accessible_plain_english
depth:           curated_essential
executive_summary: plain_language_headline
contradiction_map: reframed ("not everyone agrees — here's the other view")
source_registry: where_this_comes_from_section
confidence_scores: translated ("most experts agree", "this is debated", "early signs suggest")
technical_terms: avoided_or_explained_by_analogy
sentence_length: short_and_direct
section_emphasis: relevance_to_reader_foregrounded
```

---

## Audience detection

```python
def detect_audience(input_contract: dict) -> str:
    """
    Priority order:
    1. Explicit audience field in input_contract
    2. output_format field hints (e.g. "policy_brief" -> POLICY_MAKER)
    3. Domain class hints (e.g. SCIENTIFIC_MEDICAL -> ANALYST or TECHNICAL_SPECIALIST)
    4. Default: ANALYST
    """
    explicit = input_contract.get("audience")
    if explicit:
        return map_to_persona(explicit)

    output_format = input_contract.get("output_format", "report")
    format_map = {
        "brief":        "POLICY_MAKER",
        "article":      "JOURNALIST",
        "wiki":         "ANALYST",
        "summary":      "GENERAL_PUBLIC",
        "technical":    "TECHNICAL_SPECIALIST",
        "report":       "ANALYST"
    }
    return format_map.get(output_format, "ANALYST")
```

If audience cannot be determined and the domain suggests a non-default persona
is significantly better suited, ask one clarifying question before proceeding:
"Who's the primary reader — analyst, journalist, policy maker, specialist, or general?"

---

## Calibration config output

The audience calibrator passes a `calibration_config` dict to synthesis-engine.md:

```yaml
calibration_config:
  persona:              ANALYST|JOURNALIST|POLICY_MAKER|TECHNICAL_SPECIALIST|GENERAL_PUBLIC
  register:             string
  depth:                string
  executive_summary_style: string
  contradiction_framing: string
  source_format:        string
  confidence_format:    string
  section_emphasis:     []
  additional_sections:  []
  route_after_synthesis: string | null    # e.g. "magazine-writer" for JOURNALIST
```

---

## Feedback

Positive: output routed to magazine-writer after JOURNALIST calibration produces
          a feature article that doesn't need significant restructuring

Negative: POLICY_MAKER output still reads like an analyst report despite calibration
          → review executive_brief register settings and recommendation section template
