# Consensus & Innovation Advisor

Consensus is Agent 7 in InnovationOS AI. It receives only ASTRA, Discovery, GapFinder, Evolution, Critic, Strategy, and shared-memory outputs.

## Purpose

Consensus acts like an Executive Innovation Board. It resolves disagreements between previous agents and transforms the project into a stronger version before ReportForge.

## Consensus Engine

The engine builds an opinion matrix from previous agents, finds agreements, detects conflicts, resolves disagreements, and creates final executive consensus decisions.

## Innovation Advisor

The advisor optimizes the project title, keywords, problem statement, features, technologies, architecture, business model, roadmap, innovation opportunities, competitive differentiation, improvement report, and final optimized project.

## Optimization Engine

Optimizers are separated by responsibility:

- `title_optimizer.py`
- `keyword_optimizer.py`
- `feature_optimizer.py`
- `architecture_optimizer.py`
- `business_optimizer.py`
- `roadmap_optimizer.py`
- `innovation_engine.py`

Every recommendation includes previous-agent references.

## Decision Logic

Consensus recommends one of: Go, Go with Improvements, Prototype First, Research More, Pivot, or Do Not Proceed. The decision depends on improvement metrics, Critic risks, and Strategy readiness.

## Testing

Tests verify consensus generation, conflict resolution, title optimization, keyword optimization, problem statement optimization, feature optimization, architecture optimization, business optimization, and shared-memory updates.

