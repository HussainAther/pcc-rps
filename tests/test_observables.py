from pcc_rps.observables import measure

def test_pressure_structurally_absent():
    m=measure(["rock","paper","scissors"]*10,["paper","rock","scissors"]*10)
    assert m["pressure_candidate"] == 0.0

def test_entropy_signal_high_for_balanced_mix():
    m=measure(["rock","paper","scissors"]*20,["rock"]*60)
    assert m["chaos_candidate"] > 0.6
