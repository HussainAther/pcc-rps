from __future__ import annotations

import random
from dataclasses import asdict

from .game import Round, payoff
from .policies import FAMILIES


def make_policy(family: str, kind: str):
    return FAMILIES[family][kind]()


def simulate_match(kind0: str, kind1: str, *, family: str, rounds: int, seed: int):
    rng = random.Random(seed)
    p0, p1 = make_policy(family, kind0), make_policy(family, kind1)
    h0, h1, rows = [], [], []
    total = 0
    for i in range(rounds):
        a0 = p0.act(h0, h1, rng)
        a1 = p1.act(h1, h0, rng)
        u = payoff(a0, a1)
        total += u
        rows.append(Round(i, a0, a1, u))
        h0.append(a0); h1.append(a1)
    return {
        "family": family,
        "kind0": kind0,
        "kind1": kind1,
        "rounds": rounds,
        "seed": seed,
        "mean_payoff0": total / rounds,
        "rounds_data": [asdict(r) for r in rows],
    }
