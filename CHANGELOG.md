# Changelog

## 0.2.0

- Added the cross-game Control/context architecture falsification export.
- Preserved repeated RPS as a structural Pressure negative control; `Pressure x context` is exactly inert.
- Added 12 fixed two-family architecture agents with disjoint signature/outcome seeds and four opponent contexts.
- Frozen result: additive LOAO standardized MAE 0.5677; Control interaction 0.5305 (6.56% improvement, PASS); Chaos interaction 0.5044 (11.14% improvement); Pressure interaction 0.5677 (0.00%).
- Added `docs/CONTROL_ARCHITECTURE_PROTOCOL.md`, `validation/CONTROL_ARCHITECTURE.md`, `validation/control-architecture-export.json`, CLI support, and tests.


## 0.1.0

- Added exact repeated RPS engine.
- Added neutral, Control-like, and Chaos-like policies in two independent families.
- Added provisional public observables.
- Froze and ran the first negative-control protocol.
- Result retained as a partial/null: Pressure absence was perfectly respected, but Control/Chaos observational recovery failed cross-family.
