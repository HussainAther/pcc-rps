from pcc_rps.validation import run_negative_control

def test_negative_control_schema():
    r=run_negative_control(rounds=200,replicates=3,seed=7)
    assert r["design"]["pressure_present_by_design"] is False
    assert set(r["families"])=={"A","B"}
    for f in r["families"].values():
        assert f["neutral"]["pressure_candidate"] == 0.0
