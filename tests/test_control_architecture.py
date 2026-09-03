from pcc_rps.control_architecture import run_control_architecture


def test_architecture_schema_and_pressure_negative_control():
    r = run_control_architecture(signature_rounds=120, signature_seeds=2, outcome_rounds=120, outcome_seeds=2, signature_seed=101, outcome_seed=10001)
    assert r["game"] == "rps"
    assert r["pressure_structurally_absent"] is True
    assert r["pressure_interaction_inert"] is True
    assert abs(r["pressure_context_relative_improvement"]) < 1e-9
    assert r["targets_total"] == 4


def test_architecture_seed_sets_must_be_disjoint():
    import pytest
    with pytest.raises(ValueError):
        run_control_architecture(signature_rounds=50, signature_seeds=1, outcome_rounds=50, outcome_seeds=1, signature_seed=7, outcome_seed=7)
