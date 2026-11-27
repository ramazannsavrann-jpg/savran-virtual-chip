---
name: design-space-exploration
description: AI Chip Discovery Engine methods: search spaces, evaluation cascade, genetic algorithms, Bayesian optimisation (Optuna), MAP-Elites, MCTS, LLM-guided mutation, design memory. Use when generating or evolving variants.
---

# Design space exploration

Cascade toward millions of variants: 10,000 analytical -> 1,000 functional -> 100 synthesis -> 10 PnR -> 1 deep analysis.
Phase 1: GA + Optuna (TPE/NSGA-II) on SVIR `search_space`. Phase 2: MAP-Elites for diversity, MCTS, LLM proposes structural changes (new units, new dataflow), not just parameters.
Design memory record: variant id, SVIR, RTL hash, FUNCTIONAL result, PPA with labels, failure reason, hypothesis, deciding agent.
Self-evolving: the search reads design memory to pick what to try next (what worked, why things failed).
