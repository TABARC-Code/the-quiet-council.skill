# Domain Router

Part of: the-quiet-council v3.2.1
Load when: Phase ST-3b — after topic decomposition, before dispatching agents.
New in: v3.0.0 (Kaizen pass 7)

---

## Purpose

Twelve generic lenses work on any topic. They don't work equally well on all topics.

A question about pharmaceutical trial design needs The Scientist weighted far higher
than The Futurist. A question about political campaign strategy needs The Journalist
and The Economist at the front, The Technologist towards the back. A question about
an emerging technology needs The Technologist and The Futurist heavily weighted,
The Lawyer only if regulation is already in play.

This subskill detects the domain class, adjusts researcher emphasis weights,
modifies temperatures where the domain warrants it, and adds domain-specific
instructions to the system prompts before dispatch.

---

## Domain classification

```python
import re

DOMAIN_KEYWORDS = {
    "SCIENTIFIC_MEDICAL": [
        "trial", "study", "efficacy", "drug", "treatment", "clinical", "disease",
        "health", "vaccine", "genome", "neural", "therapy", "mechanism", "evidence",
        "meta-analysis", "randomised", "randomized", "placebo", "dosage", "pharmacology",
        "epidemiology", "pathogen", "diagnosis", "symptom", "mortality", "morbidity",
        "NHS", "FDA", "MHRA", "EMA", "WHO", "cancer", "surgery", "patient"
    ],
    "LEGAL_REGULATORY": [
        "law", "regulation", "compliance", "statute", "ruling", "court", "GDPR",
        "rights", "liability", "legislation", "enforcement", "jurisdiction", "contract",
        "patent", "copyright", "tort", "criminal", "civil", "appeals", "tribunal",
        "sanctions", "ICO", "FCA", "Ofcom", "CMA", "SEC", "FTC", "legal", "judge",
        "prosecution", "defendant", "plaintiff", "precedent", "case law"
    ],
    "TECHNOLOGY_AI": [
        "AI", "machine learning", "neural network", "LLM", "model", "algorithm",
        "software", "hardware", "API", "platform", "infrastructure", "deployment",
        "architecture", "ML", "deep learning", "transformer", "GPU", "data centre",
        "cloud", "open source", "benchmark", "inference", "training", "fine-tuning",
        "autonomous", "robotics", "semiconductor", "chip", "quantum computing"
    ],
    "POLITICAL": [
        "election", "policy", "government", "party", "war", "conflict", "diplomacy",
        "sanctions", "trade", "foreign policy", "sovereignty", "power", "state",
        "parliament", "congress", "senate", "president", "prime minister", "minister",
        "campaign", "ballot", "vote", "constituency", "geopolitics", "NATO", "UN",
        "bilateral", "multilateral", "referendum", "coup", "protest", "democracy"
    ],
    "ECONOMIC_FINANCIAL": [
        "market", "economy", "inflation", "GDP", "investment", "trade", "currency",
        "bank", "interest rate", "recession", "growth", "fiscal", "monetary", "debt",
        "bond", "equity", "stock", "hedge fund", "venture capital", "IPO", "M&A",
        "supply chain", "tariff", "subsidy", "tax", "budget", "deficit", "surplus",
        "unemployment", "wage", "pension", "insurance", "fintech", "cryptocurrency"
    ],
    "SOCIAL_CULTURAL": [
        "culture", "society", "community", "identity", "race", "gender", "class",
        "religion", "inequality", "education", "welfare", "behaviour", "norms",
        "ethnicity", "migration", "immigration", "poverty", "discrimination",
        "diversity", "inclusion", "social media", "mental health", "family",
        "marriage", "crime", "addiction", "homelessness", "youth", "ageing"
    ]
}

def classify_domain(topic: str, domain_constraints: list[str]) -> dict:
    """
    Classify topic into domain class by keyword frequency.
    Returns weights, temperature overrides, and prompt addenda for this domain.
    Multi-domain topics are handled by _merge_domain_configs().
    """
    topic_lower = topic.lower()
    constraint_text = " ".join(domain_constraints).lower()
    combined = f"{topic_lower} {constraint_text}"

    scores = {}
    for domain, keywords in DOMAIN_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw.lower() in combined)
        if score > 0:
            scores[domain] = score

    if not scores:
        return _domain_config("GENERAL")

    # Single dominant domain
    top_domain = max(scores, key=scores.get)
    top_score = scores[top_domain]
    second_scores = [v for k, v in scores.items() if k != top_domain]
    second_score = max(second_scores) if second_scores else 0

    # If top domain scores 2x the second, it's dominant
    if top_score >= 2 * max(second_score, 1):
        return _domain_config(top_domain)

    # Multi-domain: merge top two
    qualifying = [d for d, s in scores.items() if s >= second_score * 0.7][:2]
    if len(qualifying) >= 2:
        return _merge_domain_configs(qualifying[0], qualifying[1])

    return _domain_config(top_domain)


def _domain_config(domain: str) -> dict:
    """Return the weight/temperature/addenda config for a single domain.
    Weights and addenda match the Domain Classes section below exactly.
    """
    configs = {
        "SCIENTIFIC_MEDICAL": {
            "domain_class": "SCIENTIFIC_MEDICAL",
            "researcher_weights": {
                "The Scientist": 1.5,
                "The Lawyer": 1.2,
                "The Ethicist": 1.2,
                "The Practitioner": 1.3,
                "The Futurist": 0.7,
                "The Journalist": 0.8,
            },
            "temperature_overrides": {"The Scientist": 0.15},
            "prompt_addenda": {
                "all": (
                    "Focus on peer-reviewed sources. Note study design, sample sizes, "
                    "and replication status. Do not report press releases about studies "
                    "as if they were the study."
                ),
                "The Scientist": (
                    "Distinguish between RCTs, cohort studies, and meta-analyses. "
                    "Flag any conflict of interest in funding sources."
                ),
            },
        },
        "LEGAL_REGULATORY": {
            "domain_class": "LEGAL_REGULATORY",
            "researcher_weights": {
                "The Lawyer": 1.6,
                "The Economist": 1.2,
                "The Historian": 1.1,
                "The Philosopher": 1.1,
                "The Futurist": 0.6,
            },
            "temperature_overrides": {"The Lawyer": 0.15},
            "prompt_addenda": {
                "The Lawyer": (
                    "Always specify jurisdiction. Note when law is unsettled or contested. "
                    "Flag pending legislation or recent rulings that may change the picture."
                ),
            },
        },
        "TECHNOLOGY_AI": {
            "domain_class": "TECHNOLOGY_AI",
            "researcher_weights": {
                "The Technologist": 1.5,
                "The Futurist": 1.3,
                "The Economist": 1.1,
                "The Ethicist": 1.1,
                "The Historian": 0.7,
            },
            "temperature_overrides": {"The Futurist": 0.60},
            "prompt_addenda": {
                "The Technologist": (
                    "Distinguish between what the system claims to do and what benchmarks "
                    "show it actually does. Hype is endemic in this domain."
                ),
                "The Futurist": "Cite credible forecasts. Don't extrapolate from press releases.",
            },
        },
        "POLITICAL": {
            "domain_class": "POLITICAL",
            "researcher_weights": {
                "The Journalist": 1.5,
                "The Historian": 1.3,
                "The Economist": 1.2,
                "The Sociologist": 1.1,
                "The Technologist": 0.6,
            },
            "temperature_overrides": {"The Contrarian": 0.80},
            "prompt_addenda": {
                "all": (
                    "Note political framing of sources. A claim from an advocacy organisation "
                    "is not equivalent to a claim from an independent researcher, even if both "
                    "are cited."
                ),
            },
        },
        "ECONOMIC_FINANCIAL": {
            "domain_class": "ECONOMIC_FINANCIAL",
            "researcher_weights": {
                "The Economist": 1.6,
                "The Historian": 1.2,
                "The Journalist": 1.1,
                "The Psychologist": 1.1,
                "The Philosopher": 0.6,
            },
            "temperature_overrides": {},
            "prompt_addenda": {
                "The Economist": (
                    "Distinguish between mainstream economic consensus and heterodox positions. "
                    "Both exist. Neither should be silenced or assumed correct."
                ),
            },
        },
        "SOCIAL_CULTURAL": {
            "domain_class": "SOCIAL_CULTURAL",
            "researcher_weights": {
                "The Sociologist": 1.5,
                "The Psychologist": 1.3,
                "The Historian": 1.1,
                "The Philosopher": 1.1,
                "The Technologist": 0.5,
            },
            "temperature_overrides": {},
            "prompt_addenda": {
                "all": (
                    "Distinguish between evidence of difference and claims about cause. "
                    "Note cultural context for every finding — what's true in one "
                    "population may not transfer."
                ),
            },
        },
        "GENERAL": {
            "domain_class": "GENERAL",
            "researcher_weights": {},       # all default to 1.0
            "temperature_overrides": {},
            "prompt_addenda": {},
        },
    }
    return configs.get(domain, configs["GENERAL"])


def _merge_domain_configs(domain_a: str, domain_b: str) -> dict:
    """Average weights from two domain configs. No researcher drops below 0.5."""
    cfg_a = _domain_config(domain_a)
    cfg_b = _domain_config(domain_b)
    all_researchers = set(list(cfg_a["researcher_weights"].keys()) +
                          list(cfg_b["researcher_weights"].keys()))
    merged_weights = {}
    for r in all_researchers:
        w_a = cfg_a["researcher_weights"].get(r, 1.0)
        w_b = cfg_b["researcher_weights"].get(r, 1.0)
        merged_weights[r] = max(0.5, min(2.0, (w_a + w_b) / 2))
    return {
        "domain_class": f"{domain_a}+{domain_b}",
        "researcher_weights": merged_weights,
        "temperature_overrides": {**cfg_b.get("temperature_overrides", {}),
                                   **cfg_a.get("temperature_overrides", {})},
        "prompt_addenda": {**cfg_b.get("prompt_addenda", {}),
                           **cfg_a.get("prompt_addenda", {})}
    }
```

---

## Domain classes

### SCIENTIFIC / MEDICAL
Trigger keywords: trial, study, efficacy, drug, treatment, clinical, disease, health,
                  vaccine, genome, neural, therapy, mechanism, evidence, meta-analysis

```yaml
researcher_weights:
  The Scientist:     1.5     # elevated; this is their native ground
  The Lawyer:        1.2     # regulatory bodies (FDA, MHRA, EMA) heavily relevant
  The Ethicist:      1.2     # clinical ethics, consent, trial design
  The Practitioner:  1.3     # clinical reality vs trial conditions
  The Futurist:      0.7     # speculative forecasts less useful here
  The Journalist:    0.8     # public health reporting useful but not primary

temperature_overrides:
  The Scientist:     0.15    # tightest possible; empirical discipline

prompt_addenda:
  all: "Focus on peer-reviewed sources. Note study design, sample sizes, and
        replication status. Do not report press releases about studies as
        if they were the study."
  The Scientist: "Distinguish between RCTs, cohort studies, and meta-analyses.
                  Flag any conflict of interest in funding sources."
```

### LEGAL / REGULATORY
Trigger keywords: law, regulation, compliance, statute, ruling, court, GDPR, rights,
                  liability, legislation, enforcement, jurisdiction, contract, patent

```yaml
researcher_weights:
  The Lawyer:        1.6
  The Economist:     1.2     # regulatory economics, market impact
  The Historian:     1.1     # legal precedent is history
  The Philosopher:   1.1     # jurisprudence, foundational legal theory
  The Futurist:      0.6     # speculative less relevant in settled legal terrain

prompt_addenda:
  The Lawyer: "Always specify jurisdiction. Note when law is unsettled or contested.
               Flag pending legislation or recent rulings that may change the picture."
```

### TECHNOLOGY / AI / SYSTEMS
Trigger keywords: AI, model, system, software, hardware, algorithm, platform, API,
                  infrastructure, architecture, deployment, ML, LLM, neural, data

```yaml
researcher_weights:
  The Technologist:  1.5
  The Futurist:      1.3     # technology forecasting is more tractable here
  The Economist:     1.1     # platform economics, market dynamics
  The Ethicist:      1.1     # AI ethics is active and relevant
  The Historian:     0.7     # short domain history; less weight

temperature_overrides:
  The Futurist:      0.60    # slightly more speculative latitude here

prompt_addenda:
  The Technologist: "Distinguish between what the system claims to do and what
                     benchmarks show it actually does. Hype is endemic in this domain."
  The Futurist: "Cite credible forecasts. Don't extrapolate from press releases."
```

### POLITICAL / GEOPOLITICAL
Trigger keywords: election, policy, government, party, war, conflict, diplomacy,
                  sanctions, trade, foreign policy, sovereignty, power, state

```yaml
researcher_weights:
  The Journalist:    1.5     # public record and power dynamics are central
  The Historian:     1.3
  The Economist:     1.2
  The Sociologist:   1.1
  The Technologist:  0.6

temperature_overrides:
  The Contrarian:    0.80    # political consensus is especially prone to groupthink

prompt_addenda:
  all: "Note political framing of sources. A claim from an advocacy organisation
        is not equivalent to a claim from an independent researcher, even if
        both are cited."
```

### ECONOMIC / FINANCIAL
Trigger keywords: market, economy, inflation, GDP, investment, trade, currency,
                  bank, interest rate, recession, growth, fiscal, monetary

```yaml
researcher_weights:
  The Economist:     1.6
  The Historian:     1.2     # economic history is directly relevant
  The Journalist:    1.1     # financial journalism
  The Psychologist:  1.1     # behavioural economics
  The Philosopher:   0.6

prompt_addenda:
  The Economist: "Distinguish between mainstream economic consensus and heterodox
                  positions. Both exist. Neither should be silenced or assumed correct."
```

### SOCIAL / CULTURAL
Trigger keywords: culture, society, community, identity, race, gender, class,
                  religion, inequality, education, welfare, behaviour, norms

```yaml
researcher_weights:
  The Sociologist:   1.5
  The Psychologist:  1.3
  The Historian:     1.1
  The Philosopher:   1.1
  The Technologist:  0.5

prompt_addenda:
  all: "Distinguish between evidence of difference and claims about cause.
        Note cultural context for every finding — what's true in one
        population may not transfer."
```

### GENERAL (default)
Applied when no domain class is detected or the topic spans multiple domains.

```yaml
researcher_weights:   # all 1.0 — no adjustment
temperature_overrides: {}
prompt_addenda: {}
```

---

## Weight application

Weights are not model changes — they're priority signals in the synthesis.

A researcher with weight 1.5 means:
- Their findings get precedence when synthesising contested claims in this domain
- Their confidence assessments carry more weight in the overall confidence dashboard
- Their citations are checked first for convergence flagging

A researcher with weight 0.6 means:
- Their angle is still dispatched (never skipped — blind spots matter)
- Their findings are clearly contextualised as secondary in this domain
- Their confidence assessments are treated as informative but not primary

---

## Multi-domain topics

When a topic spans 2+ domain classes, the router takes the union of adjustments
and averages overlapping weights. No researcher drops below 0.5 (always dispatch)
and none exceeds 2.0 (log a warning if a single lens seems to dominate too heavily).

Example: "GDPR compliance in AI systems" → LEGAL + TECHNOLOGY
The Technologist: (1.0 + 1.5) / 2 = 1.25
The Lawyer: (1.6 + 1.0) / 2 = 1.30
The Futurist: (1.0 + 1.3) / 2 = 1.15

---

## Feedback

Positive: domain classification reduces researcher output variance on that domain
          (researchers outside their domain produce lower confidence outputs, which
          should drop once weighting is applied correctly)

Negative: domain router fires on a topic where the classification was wrong →
          log DOMAIN_MISCLASSIFICATION; review keyword triggers for that class
