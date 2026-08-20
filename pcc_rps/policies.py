from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass, field

from .game import ACTIONS, COUNTER


def _sample(dist: dict[str, float], rng: random.Random) -> str:
    x = rng.random()
    total = 0.0
    for a in ACTIONS:
        total += dist.get(a, 0.0)
        if x <= total:
            return a
    return ACTIONS[-1]


class Policy:
    def act(self, own_history: list[str], opp_history: list[str], rng: random.Random) -> str:
        raise NotImplementedError


@dataclass
class NeutralPolicy(Policy):
    def act(self, own_history, opp_history, rng):
        return rng.choice(ACTIONS)


@dataclass
class ControlPolicyA(Policy):
    window: int = 12
    exploration: float = 0.08

    def act(self, own_history, opp_history, rng):
        if not opp_history or rng.random() < self.exploration:
            return rng.choice(ACTIONS)
        counts = Counter(opp_history[-self.window:])
        pred = max(ACTIONS, key=lambda a: (counts[a], a))
        return COUNTER[pred]


@dataclass
class ControlPolicyB(Policy):
    alpha: float = 0.7
    exploration: float = 0.08
    scores: dict[str, float] = field(default_factory=lambda: {a: 1.0 for a in ACTIONS})

    def act(self, own_history, opp_history, rng):
        if opp_history:
            for a in ACTIONS:
                self.scores[a] *= self.alpha
            self.scores[opp_history[-1]] += 1.0
        if rng.random() < self.exploration:
            return rng.choice(ACTIONS)
        pred = max(ACTIONS, key=lambda a: (self.scores[a], a))
        return COUNTER[pred]


@dataclass
class ChaosPolicyA(Policy):
    # Value-preserving anti-predictability: conditional mixing depends on own recent action.
    stick: float = 0.15

    def act(self, own_history, opp_history, rng):
        if not own_history:
            return rng.choice(ACTIONS)
        last = own_history[-1]
        others = [a for a in ACTIONS if a != last]
        if rng.random() < self.stick:
            return last
        return rng.choice(others)


@dataclass
class ChaosPolicyB(Policy):
    # Deterministic cycle with randomized phase jitter; hard to exploit by marginal-frequency models.
    jitter: float = 0.18

    def act(self, own_history, opp_history, rng):
        if not own_history:
            return rng.choice(ACTIONS)
        idx = ACTIONS.index(own_history[-1])
        if rng.random() < self.jitter:
            return rng.choice(ACTIONS)
        return ACTIONS[(idx + 1) % 3]


FAMILIES = {
    "A": {"neutral": NeutralPolicy, "control": ControlPolicyA, "chaos": ChaosPolicyA},
    "B": {"neutral": NeutralPolicy, "control": ControlPolicyB, "chaos": ChaosPolicyB},
}
