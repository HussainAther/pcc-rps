from __future__ import annotations

from dataclasses import dataclass

ACTIONS = ("rock", "paper", "scissors")
BEATS = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
COUNTER = {v: k for k, v in BEATS.items()}


def payoff(a: str, b: str) -> int:
    if a == b:
        return 0
    return 1 if BEATS[a] == b else -1


@dataclass(frozen=True)
class Round:
    index: int
    a0: str
    a1: str
    payoff0: int

    @property
    def payoff1(self) -> int:
        return -self.payoff0
