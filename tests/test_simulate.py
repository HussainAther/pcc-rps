from pcc_rps.simulate import simulate_match

def test_deterministic():
    a=simulate_match("control","neutral",family="A",rounds=50,seed=3)
    b=simulate_match("control","neutral",family="A",rounds=50,seed=3)
    assert a==b
    assert len(a["rounds_data"])==50
