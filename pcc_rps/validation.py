from __future__ import annotations

import json
import statistics
from pathlib import Path

from .observables import measure
from .simulate import simulate_match


def _axis_eval(family: str, kind: str, seeds: list[int], rounds: int):
    vals = []
    for seed in seeds:
        r = simulate_match(kind, "neutral", family=family, rounds=rounds, seed=seed)
        own = [x["a0"] for x in r["rounds_data"]]
        opp = [x["a1"] for x in r["rounds_data"]]
        vals.append(measure(own, opp))
    keys = vals[0]
    return {k: statistics.mean(v[k] for v in vals) for k in keys}


def run_negative_control(*, rounds: int = 1200, replicates: int = 24, seed: int = 91001):
    seeds = [seed + 101*i for i in range(replicates)]
    fam = {}
    for family in ("A", "B"):
        neutral = _axis_eval(family, "neutral", seeds, rounds)
        control = _axis_eval(family, "control", seeds, rounds)
        chaos = _axis_eval(family, "chaos", seeds, rounds)
        checks = {
            "pressure_absent_neutral": abs(neutral["pressure_candidate"]) < 1e-12,
            "pressure_absent_control": abs(control["pressure_candidate"]) < 1e-12,
            "pressure_absent_chaos": abs(chaos["pressure_candidate"]) < 1e-12,
            "control_signal_exceeds_neutral": control["control_candidate"] > neutral["control_candidate"] + 0.02,
            "chaos_signal_exceeds_neutral": chaos["chaos_candidate"] > neutral["chaos_candidate"] + 0.02,
        }
        fam[family] = {"neutral": neutral, "control": control, "chaos": chaos, "checks": checks, "passed": all(checks.values())}
    return {
        "schema_version": 1,
        "design": {"rounds": rounds, "replicates": replicates, "seed": seed, "pressure_present_by_design": False},
        "families": fam,
        "negative_control_confirmed": all(x["passed"] for x in fam.values()),
        "interpretation": "Repeated RPS is used as a two-axis Control/Chaos laboratory and a negative control for Pressure. It is not evidence that PCC is universally three-dimensional in every game.",
    }


def write_negative_control(path: str | Path, **kwargs):
    report = run_negative_control(**kwargs)
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n")
    return report
