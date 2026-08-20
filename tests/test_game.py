from pcc_rps.game import payoff

def test_payoff_cycle():
    assert payoff("rock","scissors") == 1
    assert payoff("rock","paper") == -1
    assert payoff("paper","paper") == 0
