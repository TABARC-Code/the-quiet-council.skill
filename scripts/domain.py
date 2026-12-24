"""
domain.py — The Quiet Council v3.2.1
Domain classification: detects topic domain, returns researcher weights,
temperature overrides, and prompt addenda for ST-3b.

Author: TABARC-Code
Part of: the-quiet-council skill
"""

from __future__ import annotations

import copy
import json
import re
import sys

DOMAIN_KEYWORDS = {
    "SCIENTIFIC_MEDICAL": [
        "trial", "study", "efficacy", "drug", "treatment", "clinical", "disease",
        "health", "vaccine", "genome", "neural", "therapy", "mechanism", "evidence",
        "meta-analysis", "randomised", "randomized", "placebo", "dosage", "pharmacology",
        "epidemiology", "pathogen", "diagnosis", "symptom", "mortality", "morbidity",
        "NHS", "FDA", "MHRA", "EMA", "WHO", "cancer", "surgery", "patient",
    ],
    "LEGAL_REGULATORY": [
        "law", "regulation", "compliance", "statute", "ruling", "court", "GDPR",
        "rights", "liability", "legislation", "enforcement", "jurisdiction", "contract",
        "patent", "copyright", "tort", "criminal", "civil", "appeals", "tribunal",
        "sanctions", "ICO", "FCA", "Ofcom", "CMA", "SEC", "FTC", "legal", "judge",
        "prosecution", "defendant", "plaintiff", "precedent", "case law",
    ],
    "TECHNOLOGY_AI": [
        "AI", "machine learning", "neural network", "LLM", "model", "algorithm",
        "software", "hardware", "API", "platform", "infrastructure", "deployment",
        "architecture", "ML", "deep learning", "transformer", "GPU", "data centre",
        "cloud", "open source", "benchmark", "inference", "training", "fine-tuning",
        "autonomous", "robotics", "semiconductor", "chip", "quantum computing",
    ],
    "POLITICAL": [
        "election", "policy", "government", "party", "war", "conflict", "diplomacy",
        "sanctions", "trade", "foreign policy", "sovereignty", "power", "state",
        "parliament", "congress", "senate", "president", "prime minister", "minister",
        "campaign", "ballot", "vote", "constituency", "geopolitics", "NATO", "UN",
        "bilateral", "multilateral", "referendum", "coup", "protest", "democracy",
    ],
    "ECONOMIC_FINANCIAL": [
        "market", "economy", "inflation", "GDP", "investment", "trade", "currency",
        "bank", "interest rate", "recession", "growth", "fiscal", "monetary", "debt",
        "bond", "equity", "stock", "hedge fund", "venture capital", "IPO", "M&A",
        "supply chain", "tariff", "subsidy", "tax", "budget", "deficit", "surplus",
        "unemployment", "wage", "pension", "insurance", "fintech", "cryptocurrency",
    ],
    "SOCIAL_CULTURAL": [
        "culture", "society", "community", "identity", "race", "gender", "class",
        "religion", "inequality", "education", "welfare", "behaviour", "norms",
        "ethnicity", "migration", "immigration", "poverty", "discrimination",
        "diversity", "inclusion", "social media", "mental health", "family",
        "marriage", "crime", "addiction", "homelessness", "youth", "ageing",
    ],
}

DOMAIN_CONFIGS = {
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
                "is not equivalent to a claim from an independent researcher."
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
                "Note cultural context — what's true in one population may not transfer."
            ),
        },
    },
    "GENERAL": {
        "domain_class": "GENERAL",
        "researcher_weights": {},
        "temperature_overrides": {},
        "prompt_addenda": {},
    },
}


def _has_word(text: str, keyword: str) -> bool:
    """Whole-word match, so 'AI' is not found inside 'maintain'. Text is already lower case."""
    return re.search(r"(?<![a-z0-9])" + re.escape(keyword.lower()) + r"(?![a-z0-9])", text) is not None


def classify_domain(topic: str, domain_constraints: list[str] | None = None) -> dict:
    """
    Classify topic into domain class by keyword frequency.
    Returns config dict with domain_class, researcher_weights,
    temperature_overrides, and prompt_addenda.
    Multi-domain topics are merged via _merge_domain_configs().
    """
    combined = (topic + " " + " ".join(domain_constraints or [])).lower()

    scores: dict[str, int] = {}
    for domain, keywords in DOMAIN_KEYWORDS.items():
        score = sum(1 for kw in keywords if _has_word(combined, kw))
        if score > 0:
            scores[domain] = score

    if not scores:
        return copy.deepcopy(DOMAIN_CONFIGS["GENERAL"])

    top_domain = max(scores, key=scores.get)
    top_score = scores[top_domain]
    second_scores = [v for k, v in scores.items() if k != top_domain]
    second_score = max(second_scores) if second_scores else 0

    if top_score >= 2 * max(second_score, 1):
        return copy.deepcopy(DOMAIN_CONFIGS[top_domain])

    qualifying = sorted(
        [d for d, s in scores.items() if s >= second_score * 0.7],
        key=lambda d: scores[d],
        reverse=True,
    )[:2]

    if len(qualifying) >= 2:
        return _merge_domain_configs(qualifying[0], qualifying[1])

    return copy.deepcopy(DOMAIN_CONFIGS[top_domain])


def _merge_domain_configs(domain_a: str, domain_b: str) -> dict:
    """
    Average weights from two domain configs.
    No researcher drops below 0.5 or rises above 2.0.
    """
    cfg_a = DOMAIN_CONFIGS.get(domain_a, DOMAIN_CONFIGS["GENERAL"])
    cfg_b = DOMAIN_CONFIGS.get(domain_b, DOMAIN_CONFIGS["GENERAL"])

    all_researchers = set(
        list(cfg_a["researcher_weights"].keys()) +
        list(cfg_b["researcher_weights"].keys())
    )
    merged = {}
    for r in all_researchers:
        w_a = cfg_a["researcher_weights"].get(r, 1.0)
        w_b = cfg_b["researcher_weights"].get(r, 1.0)
        merged[r] = round(max(0.5, min(2.0, (w_a + w_b) / 2)), 2)

    return {
        "domain_class": f"{domain_a}+{domain_b}",
        "researcher_weights": merged,
        "temperature_overrides": {
            **cfg_b.get("temperature_overrides", {}),
            **cfg_a.get("temperature_overrides", {}),
        },
        "prompt_addenda": {
            **cfg_b.get("prompt_addenda", {}),
            **cfg_a.get("prompt_addenda", {}),
        },
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Quiet Council — domain classification")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--constraints", nargs="*", default=[])
    args = parser.parse_args()

    result = classify_domain(args.topic, args.constraints)
    print(json.dumps(result, indent=2))
