# Entity Index

Part of: the-quiet-council v3.2.1
Auto-populated by sessions. Manually seeded with structural entities.

This is the spider's web. Enter any node, follow the links.
An agent traversing [[Cognitive Bias]] walks to [[Dunning-Kruger Effect]], finds
a session-confirmed dispute, and knows before it fires a single Sonar call that
this ground is contested and which source carries the weight.

Convention:
  [[Entity Name]]           — plain link
  [[Entity Name|alt text]]  — link with display text
  derived_from::[[Source]]  — named relationship
  contradicts::[[Claim]]
  supports::[[Claim]]
  related_to::[[Entity]]
  challenged_by::[[Research]]

New entities added during a session go at the bottom of the relevant section.
Run a sort pass when the file exceeds 200 entries.

---

## Structural entities (always present)

### [[The Quiet Council]]
- Type: skill_system
- Version: 2.0.0
- Related: [[Perplexity Sonar API]], [[Width Scaling]], [[Knowledge Graph]]
- Wiki page: wiki/the-quiet-council.md *(generated on first session)*

### [[Perplexity Sonar API]]
- Type: technology_product
- Related: [[sonar-pro]], [[sonar-deep-research]], [[The Quiet Council]]
- Models: [[sonar]], [[sonar-pro]], [[sonar-deep-research]]
- API docs: https://docs.perplexity.ai

### [[Width Scaling]]
- Type: research_concept
- derived_from::[[WideSeek-R1]]
- Related: [[Depth Scaling]], [[Multi-Agent Orchestration]], [[Context Isolation]]
- Definition: orchestrating parallel subagents to address problems beyond the capacity
  of a single agent; the primary bottleneck as tasks expand in breadth shifts from
  individual competence to organisational capability

### [[Context Isolation]]
- Type: architectural_pattern
- derived_from::[[WideSeek-R1]]
- Related: [[Width Scaling]], [[Context Pollution]]
- Definition: each agent runs with a fully isolated context; no injected prior findings
  from sibling agents; prevents context pollution degrading performance

### [[Context Pollution]]
- Type: failure_mode
- contradicts::[[Context Isolation]]
- Related: [[Width Scaling]], [[Multi-Agent Orchestration]]
- Definition: accumulated irrelevant information from prior subtasks degrading agent
  reasoning quality on the current subtask

### [[Knowledge Graph]]
- Type: architectural_component
- Related: [[Wikilinks]], [[Confirmed Facts]], [[Disputed Claims]], [[Spider Trail]]
- Files: knowledge-graph/confirmed-facts.md, knowledge-graph/disputed-claims.md

### [[Spider Trail]]
- Type: navigation_mechanism
- Related: [[Wikilinks]], [[Knowledge Graph]], [[Entity Index]]
- Definition: the set of [[wikilinks]] produced at the end of each session, allowing
  agents to traverse related concepts without re-searching known ground

### [[Wikilinks]]
- Type: convention
- derived_from::[[Karpathy LLM Wiki]]
- Related: [[Spider Trail]], [[Knowledge Graph]], [[Entity Index]]
- Syntax: [[Entity Name]] — Obsidian-compatible, plain markdown, no database needed

### [[Contrarian]]
- Type: agent_role
- Related: [[The Quiet Council]], [[Adversarial Brief]], [[Contradiction Map]]
- Model: sonar-deep-research (always, regardless of session depth)
- Temperature: 0.70
- Brief: find what the twelve mainstream researchers structurally cannot find

### [[Contradiction Map]]
- Type: output_component
- Related: [[TYPE_A]], [[TYPE_B]], [[TYPE_C]], [[TYPE_D]], [[TYPE_E]]
- Files: subskills/contradiction-engine.md

### [[TYPE_A Contradiction]]
- Type: contradiction_class
- Definition: direct factual contradiction between two researcher outputs
- Priority: CRITICAL when both sides are HIGH confidence

### [[TYPE_B Contradiction]]
- Type: contradiction_class
- Definition: definitional conflict — same term used differently, incompatible conclusions
- Route: refer to The Philosopher for resolution

### [[TYPE_C Contradiction]]
- Type: contradiction_class
- Definition: framing conflict — same outcome described as benefit by one, harm by another
- Note: may be irresolvable; map both framings explicitly

### [[TYPE_D Contradiction]]
- Type: contradiction_class
- Definition: Contrarian directly challenges a mainstream researcher finding
- Priority: always surface; never smooth over

### [[TYPE_E Contradiction]]
- Type: contradiction_class
- Definition: current session finding conflicts with a prior CONFIRMED fact in the graph
- Priority: CRITICAL; investigate before synthesis; may indicate stale confirmed fact

### [[Confirmed Facts]]
- Type: knowledge_graph_layer
- Threshold: 3+ independent researchers in agreement
- File: knowledge-graph/confirmed-facts.md

### [[Disputed Claims]]
- Type: knowledge_graph_layer
- File: knowledge-graph/disputed-claims.md
- Resolution: when resolved, move to confirmed-facts.md

### [[Convergent Source]]
- Type: citation_signal
- Definition: a source independently retrieved by 3 or more researcher agents
- Significance: strong signal of load-bearing importance in this topic

### [[TIER_1 Source]]
- Type: citation_quality
- Domains: arxiv.org, pubmed, jstor, nature.com, .ac.uk, .edu, nih.gov, who.int

### [[TIER_4 Source]]
- Type: citation_quality
- Domains: reddit, twitter/x, facebook, personal blogs
- Warning: triggers confidence caveat when > 15% of session sources

---

## Research concept entities

### [[WideSeek-R1]]
- Type: research_paper
- Authors: Xu et al.
- Date: February 2026
- URL: https://arxiv.org/abs/2602.04634
- Key finding: width scaling via multi-agent systems becomes essential as tasks
  grow broader; 4B model matches 671B single-agent via parallelism
- Related: [[Width Scaling]], [[MARL]], [[Multi-Agent Orchestration]]

### [[Karpathy LLM Wiki]]
- Type: architecture_reference
- Related: [[Wikilinks]], [[Knowledge Graph]]
- Key idea: folders of markdown files with [[wikilinks]] become a traversable
  knowledge graph for LLM agents; no database required; discipline is the schema

### [[Perplexity Skills Design]]
- Type: research_article
- Source: research.perplexity.ai, May 2026
- Key findings:
  - Every sentence in a skill has a token cost paid on every session
  - Hub-and-spoke pattern keeps skills focused
  - Multilevel hierarchy indispensable for large topic domains
  - Self-generated skills provide no benefit on average
- Related: [[Token Discipline]], [[Hub-and-Spoke]], [[The Quiet Council]]

### [[Multi-Agent Orchestration]]
- Type: research_domain
- Related: [[Width Scaling]], [[WideSeek-R1]], [[Context Isolation]]

### [[MARL]]
- Type: technique
- Full name: Multi-Agent Reinforcement Learning
- derived_from::[[WideSeek-R1]]
- Related: [[Multi-Agent Orchestration]], [[Width Scaling]]

---
*Entries below this line are added by sessions. Do not manually edit session entries.*
---
