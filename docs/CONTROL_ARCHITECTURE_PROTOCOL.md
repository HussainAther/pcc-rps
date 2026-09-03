# RPS Control-Architecture Protocol

## Purpose

Test the cross-game architectural hypothesis in repeated RPS without inventing a Pressure axis that the frozen RPS measurement contract explicitly declares absent.

## Frozen architecture comparison

For each outcome target, fit leave-one-agent-out ridge models using agent signatures measured on disjoint seeds:

- additive: `behavior ~ Pressure + Control + Chaos + context`
- Pressure-modulatory: additive + `Pressure x context`
- Control-modulatory: additive + `Control x context`
- Chaos-modulatory: additive + `Chaos x context`

Pressure is fixed at exactly zero for every RPS agent. Therefore `Pressure x context` is required to be inert and serves as an architectural negative control.

## Agents and contexts

Twelve fixed synthetic agents are created from two independent RPS policy families and six prespecified neutral/Control/Chaos mixture patterns. No Pressure mechanism is mixed into any agent.

Outcome contexts are neutral, held-out-family Control, held-out-family Chaos, and an exogenous rock-biased opponent.

## Targets

- mean payoff
- win rate
- counter rate
- normalized action entropy

## Prospective Control criterion

Control modulation passes only if:

1. aggregate standardized leave-one-agent-out MAE improves by at least 5% over the additive model; and
2. at least 2 of 4 behavioral targets improve.

Missing Pressure modulation is not a failure; nonzero Pressure modulation would instead indicate a violation of the RPS negative-control contract.
