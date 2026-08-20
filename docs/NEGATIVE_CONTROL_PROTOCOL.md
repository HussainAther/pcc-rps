# Repeated-RPS Negative-Control Protocol

## Purpose

Test whether the cross-game PCC framework can correctly represent an environment where one proposed axis is structurally absent.

## Frozen design

- standard simultaneous repeated rock-paper-scissors;
- no stakes escalation, resource depletion, or commitment state;
- Pressure is absent by construction;
- two independently coded policy families implement Control-like adaptation and Chaos-like anti-predictability;
- neutral policy is iid uniform play;
- evaluation uses fresh deterministic seeds.

## Prespecified checks

In both families:

1. Pressure candidate equals zero for neutral, Control, and Chaos policies.
2. Control candidate exceeds neutral by at least 0.02.
3. Chaos candidate exceeds neutral by at least 0.02.

Failure is retained. Thresholds are not changed after the default run.
