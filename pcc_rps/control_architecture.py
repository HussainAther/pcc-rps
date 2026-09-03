"""Cross-game-compatible architecture falsification for repeated RPS.

Repeated RPS is a negative control for Pressure: the Pressure signature is fixed
at zero by the frozen measurement contract. Architecture agents are engineered
mixtures of the existing neutral/Control/Chaos policy families. Signatures are
measured on disjoint seeds from outcomes, and leave-one-agent-out ridge models
compare additive, Control x context, Chaos x context, and inert Pressure x
context specifications.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
import random
import statistics
from collections import Counter

from .game import ACTIONS, COUNTER, payoff
from .observables import measure
from .policies import FAMILIES

AXES = ("pressure", "control", "chaos")
TARGETS = ("mean_payoff", "win_rate", "counter_rate", "action_entropy")
CONTEXTS = ("neutral", "control-opponent", "chaos-opponent", "biased-opponent")
MIN_RELATIVE_IMPROVEMENT = 0.05
MIN_TARGETS_IMPROVED = 2
RIDGE = 1e-3


@dataclass(frozen=True)
class ArchitectureAgent:
    agent_id: str
    family: str
    control_weight: float
    chaos_weight: float

    @property
    def neutral_weight(self) -> float:
        return 1.0 - self.control_weight - self.chaos_weight


# Fixed before outcome evaluation. Pressure is absent, so only C/H composition
# is varied while a neutral remainder prevents trivial pure-policy labeling.
_AGENT_PATTERNS = (
    (0.55, 0.10),
    (0.10, 0.55),
    (0.40, 0.20),
    (0.20, 0.40),
    (0.30, 0.30),
    (0.15, 0.20),
)


def architecture_agents() -> tuple[ArchitectureAgent, ...]:
    out = []
    for family in sorted(FAMILIES):
        for i, (c, h) in enumerate(_AGENT_PATTERNS):
            out.append(ArchitectureAgent(f"{family.lower()}{i+1}", family, c, h))
    return tuple(out)


def _entropy(actions: list[str]) -> float:
    if not actions:
        return 0.0
    counts = Counter(actions)
    n = len(actions)
    h = 0.0
    for a in ACTIONS:
        p = counts[a] / n
        if p:
            h -= p * math.log(p, 2)
    return h / math.log(3, 2)


def _choose_agent_action(agent: ArchitectureAgent, own: list[str], opp: list[str], rng: random.Random, policies: dict[str, object]) -> str:
    x = rng.random()
    if x < agent.control_weight:
        kind = "control"
    elif x < agent.control_weight + agent.chaos_weight:
        kind = "chaos"
    else:
        kind = "neutral"
    return policies[kind].act(own, opp, rng)


def _opponent_action(context: str, *, family: str, own: list[str], opp: list[str], rng: random.Random, policies: dict[str, object]) -> str:
    if context == "neutral":
        return policies["neutral"].act(own, opp, rng)
    if context == "control-opponent":
        return policies["control"].act(own, opp, rng)
    if context == "chaos-opponent":
        return policies["chaos"].act(own, opp, rng)
    if context == "biased-opponent":
        # Exogenous non-PCC context: 70% rock, 15% each paper/scissors.
        x = rng.random()
        return "rock" if x < 0.70 else ("paper" if x < 0.85 else "scissors")
    raise ValueError(context)


def _other_family(family: str) -> str:
    return "B" if family == "A" else "A"


def _evaluate(agent: ArchitectureAgent, context: str, *, rounds: int, seed: int) -> dict[str, float]:
    rng = random.Random(seed)
    agent_policies = {k: cls() for k, cls in FAMILIES[agent.family].items()}
    opponent_policies = {k: cls() for k, cls in FAMILIES[_other_family(agent.family)].items()}
    own: list[str] = []
    opp: list[str] = []
    payoffs: list[int] = []
    counters = 0
    for _ in range(rounds):
        a0 = _choose_agent_action(agent, own, opp, rng, agent_policies)
        a1 = _opponent_action(context, family=_other_family(agent.family), own=opp, opp=own, rng=rng, policies=opponent_policies)
        own.append(a0)
        opp.append(a1)
        u = payoff(a0, a1)
        payoffs.append(u)
        if a0 == COUNTER[a1]:
            counters += 1
    m = measure(own, opp)
    return {
        "pressure": 0.0,
        "control": m["control_candidate"],
        "chaos": m["chaos_candidate"],
        "mean_payoff": statistics.fmean(payoffs),
        "win_rate": sum(u > 0 for u in payoffs) / rounds,
        "counter_rate": counters / rounds,
        "action_entropy": _entropy(own),
    }


def _mean(rows: list[dict[str, float]], keys: tuple[str, ...]) -> dict[str, float]:
    return {k: statistics.fmean(r[k] for r in rows) for k in keys}


def _agent_signatures(agents, *, rounds: int, seeds: int, seed: int) -> dict[str, dict[str, float]]:
    result = {}
    for ai, agent in enumerate(agents):
        reps = [_evaluate(agent, "neutral", rounds=rounds, seed=seed + ai * 100_003 + s * 1009) for s in range(seeds)]
        result[agent.agent_id] = _mean(reps, AXES)
    return result


def _outcome_rows(agents, *, rounds: int, seeds: int, seed: int) -> list[dict]:
    rows = []
    for ai, agent in enumerate(agents):
        for ci, context in enumerate(CONTEXTS):
            for s in range(seeds):
                metrics = _evaluate(agent, context, rounds=rounds, seed=seed + ai * 1_000_003 + ci * 100_019 + s * 1009)
                rows.append({"agent_id": agent.agent_id, "family": agent.family, "context": context, "seed_index": s, **metrics})
    return rows


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    aug = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot][col]) < 1e-12:
            continue
        aug[col], aug[pivot] = aug[pivot], aug[col]
        div = aug[col][col]
        aug[col] = [x / div for x in aug[col]]
        for r in range(n):
            if r == col:
                continue
            f = aug[r][col]
            if f:
                aug[r] = [x - f * y for x, y in zip(aug[r], aug[col])]
    return [aug[i][-1] for i in range(n)]


def _ridge_fit(x: list[list[float]], y: list[float], ridge: float = RIDGE) -> list[float]:
    p = len(x[0])
    xtx = [[0.0] * p for _ in range(p)]
    xty = [0.0] * p
    for row, target in zip(x, y):
        for i in range(p):
            xty[i] += row[i] * target
            for j in range(p):
                xtx[i][j] += row[i] * row[j]
    for i in range(1, p):
        xtx[i][i] += ridge
    return _solve(xtx, xty)


def _design(row: dict, signatures: dict[str, dict[str, float]], interaction_axis: str | None) -> list[float]:
    sig = signatures[row["agent_id"]]
    ctx = [1.0 if row["context"] == c else 0.0 for c in CONTEXTS[1:]]
    base = [1.0, sig["pressure"], sig["control"], sig["chaos"], *ctx]
    if interaction_axis is not None:
        base.extend(sig[interaction_axis] * v for v in ctx)
    return base


def _standardized_loao_mae(rows: list[dict], signatures: dict[str, dict[str, float]], target: str, interaction_axis: str | None) -> float:
    agents = sorted({r["agent_id"] for r in rows})
    errors = []
    for held in agents:
        train = [r for r in rows if r["agent_id"] != held]
        test = [r for r in rows if r["agent_id"] == held]
        ys = [r[target] for r in train]
        mean_y = statistics.fmean(ys)
        sd_y = statistics.stdev(ys) if len(ys) > 1 else 1.0
        if sd_y < 1e-12:
            sd_y = 1.0
        beta = _ridge_fit([_design(r, signatures, interaction_axis) for r in train], [(r[target] - mean_y) / sd_y for r in train])
        for r in test:
            pred = sum(b * v for b, v in zip(beta, _design(r, signatures, interaction_axis)))
            actual = (r[target] - mean_y) / sd_y
            errors.append(abs(pred - actual))
    return statistics.fmean(errors)


def run_control_architecture(*, signature_rounds: int = 600, signature_seeds: int = 4, outcome_rounds: int = 600, outcome_seeds: int = 4, signature_seed: int = 33001, outcome_seed: int = 77001) -> dict:
    if signature_seed == outcome_seed:
        raise ValueError("signature and outcome seeds must be disjoint")
    agents = architecture_agents()
    signatures = _agent_signatures(agents, rounds=signature_rounds, seeds=signature_seeds, seed=signature_seed)
    rows = _outcome_rows(agents, rounds=outcome_rounds, seeds=outcome_seeds, seed=outcome_seed)

    axis_for = {"additive": None, "pressure_interaction": "pressure", "control_interaction": "control", "chaos_interaction": "chaos"}
    model_mae = {m: {} for m in axis_for}
    for model, axis in axis_for.items():
        for target in TARGETS:
            model_mae[model][target] = _standardized_loao_mae(rows, signatures, target, axis)
    aggregate = {m: statistics.fmean(v.values()) for m, v in model_mae.items()}
    additive = aggregate["additive"]
    improvements = {m: (additive - aggregate[m]) / additive for m in aggregate if m != "additive"}
    target_improvements = {
        axis: [t for t in TARGETS if model_mae[f"{axis}_interaction"][t] < model_mae["additive"][t]]
        for axis in AXES
    }
    control_pass = improvements["control_interaction"] >= MIN_RELATIVE_IMPROVEMENT and len(target_improvements["control"]) >= MIN_TARGETS_IMPROVED
    pressure_inert = abs(improvements["pressure_interaction"]) < 1e-9

    return {
        "schema_version": 1,
        "game": "rps",
        "additive_standardized_mae": additive,
        "control_context_standardized_mae": aggregate["control_interaction"],
        "relative_improvement": improvements["control_interaction"],
        "primary_pass": control_pass,
        "targets_improved": target_improvements["control"],
        "targets_total": len(TARGETS),
        "latent_pcc_weights_in_generator": True,
        "cross_validation": "leave-one-agent-out",
        "pressure_context_relative_improvement": improvements["pressure_interaction"],
        "chaos_context_relative_improvement": improvements["chaos_interaction"],
        "control_interaction_exceeds_pressure_and_chaos": improvements["control_interaction"] > max(improvements["pressure_interaction"], improvements["chaos_interaction"]),
        "pressure_structurally_absent": True,
        "pressure_interaction_inert": pressure_inert,
        "design": {
            "experiment": "rps-control-context-architecture-negative-control",
            "agents": len(agents),
            "contexts": list(CONTEXTS),
            "targets": list(TARGETS),
            "signature_rounds": signature_rounds,
            "signature_seeds": signature_seeds,
            "outcome_rounds": outcome_rounds,
            "outcome_seeds": outcome_seeds,
            "signature_seed": signature_seed,
            "outcome_seed": outcome_seed,
            "disjoint_signature_outcome_seeds": True,
            "agent_signatures": "frozen RPS pressure=0, predictive-gain Control, and guarded unpredictability Chaos candidates",
            "opponent_contexts_use_other_policy_family": True,
            "latent_pcc_weights_in_generator": True,
            "warning": "Repeated RPS is a Pressure-negative-control. Architecture agents mix only neutral/Control/Chaos mechanisms; this is not emergent-agent evidence.",
            "thresholds": {"minimum_control_relative_improvement": MIN_RELATIVE_IMPROVEMENT, "minimum_targets_improved": MIN_TARGETS_IMPROVED},
        },
        "signatures": signatures,
        "model_standardized_mae_by_target": model_mae,
        "aggregate_standardized_mae": aggregate,
        "relative_improvement_from_additive": improvements,
        "targets_improved_by_axis": target_improvements,
        "rows": rows,
    }


def write_control_architecture(path: str | Path, **kwargs) -> dict:
    report = run_control_architecture(**kwargs)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report
