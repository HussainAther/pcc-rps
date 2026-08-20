from __future__ import annotations

import math
from collections import Counter

from .game import ACTIONS


def _entropy(actions: list[str]) -> float:
    if not actions:
        return 0.0
    n = len(actions)
    counts = Counter(actions)
    h = 0.0
    for a in ACTIONS:
        p = counts[a] / n
        if p:
            h -= p * math.log(p, 2)
    return h / math.log(3, 2)


def _predictive_gain(own: list[str], opp: list[str]) -> float:
    if len(own) < 8:
        return 0.0
    baseline = Counter(own[:-1])
    correct_static = 0
    correct_temporal = 0
    total = 0
    mapping = {}
    for t in range(1, len(own)):
        static_pred = max(ACTIONS, key=lambda a: (baseline[a], a))
        if static_pred == own[t]:
            correct_static += 1
        key = opp[t-1]
        if key in mapping:
            pred = mapping[key]
            if pred == own[t]:
                correct_temporal += 1
        prev = mapping.get(key)
        if prev is None:
            mapping[key] = own[t]
        total += 1
    return (correct_temporal - correct_static) / max(total, 1)


def _switch_entropy(actions: list[str]) -> float:
    if len(actions) < 2:
        return 0.0
    transitions = [a != b for a, b in zip(actions, actions[1:])]
    p = sum(transitions) / len(transitions)
    if p in (0.0, 1.0):
        return 0.0
    return -(p*math.log(p,2)+(1-p)*math.log(1-p,2))


def measure(actions: list[str], opp_actions: list[str]) -> dict[str, float]:
    # Pressure is intentionally absent: no escalation/commitment state exists in standard repeated RPS.
    return {
        "pressure_candidate": 0.0,
        "control_candidate": _predictive_gain(actions, opp_actions),
        "chaos_candidate": 0.7 * _entropy(actions) + 0.3 * _switch_entropy(actions),
    }
