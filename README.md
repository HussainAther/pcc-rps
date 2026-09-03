# pcc-rps

A deliberately minimal repeated rock-paper-scissors laboratory for cross-game PCC validation.

This repo is **not** a three-axis PCC confirmation environment. Its purpose is almost the opposite: standard repeated RPS has no natural strategic Pressure dimension in the sense used by the poker work. It therefore serves as a negative control for whether the comparison framework can leave an axis absent instead of forcing every game into the same latent structure.

The repo includes:

- exact simultaneous RPS dynamics;
- neutral, Control-like, and Chaos-like synthetic policies;
- two independent policy families;
- provisional Control/Chaos observables;
- a Pressure observable fixed at zero by design;
- a frozen negative-control validation protocol.

## Install and test

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

## Run the frozen negative control

```bash
python -m pcc_rps.cli negative-control
```

See `docs/MEASUREMENT_CONTRACT.md` and `docs/NEGATIVE_CONTROL_PROTOCOL.md`.

## Frozen v0.1.0 result

The first preregistered negative-control run produced a partial/null result. Pressure was correctly absent in every condition, but the provisional Control and Chaos observables did not recover their synthetic mechanisms across both policy families. In particular, iid-uniform neutral play is already maximally entropic, demonstrating that marginal entropy is not a valid standalone Chaos detector in repeated RPS.

See `docs/FROZEN_RESULT_v0.1.0.md` and `validation/negative-control.json`.

## Cross-game architecture export

Repeated RPS now includes a frozen architecture-level export for the shared PCC cross-game falsification. Pressure remains structurally absent and serves as a negative control. The default run finds that `Control x context` improves leave-one-agent-out standardized prediction error by **6.56%**, while `Chaos x context` improves it by **11.14%** and `Pressure x context` is exactly inert.

Run:

```bash
python -m pcc_rps.cli control-architecture-export \
  --output validation/control-architecture-export.json
```

See `docs/CONTROL_ARCHITECTURE_PROTOCOL.md` and `validation/CONTROL_ARCHITECTURE.md`.
