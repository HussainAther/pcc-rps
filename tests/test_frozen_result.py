import json
from pathlib import Path


def test_frozen_result_records_pressure_negative_control():
    root = Path(__file__).resolve().parents[1]
    r = json.loads((root / "validation/negative-control.json").read_text())
    for fam in r["families"].values():
        assert fam["checks"]["pressure_absent_neutral"]
        assert fam["checks"]["pressure_absent_control"]
        assert fam["checks"]["pressure_absent_chaos"]
    assert r["negative_control_confirmed"] is False
