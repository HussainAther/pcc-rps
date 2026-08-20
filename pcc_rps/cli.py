from __future__ import annotations
import argparse, json
from pathlib import Path
from .simulate import simulate_match
from .validation import write_negative_control


def main(argv=None):
    p = argparse.ArgumentParser(prog="pcc-rps")
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("simulate")
    s.add_argument("--family", choices=["A","B"], default="A")
    s.add_argument("--p0", choices=["neutral","control","chaos"], default="control")
    s.add_argument("--p1", choices=["neutral","control","chaos"], default="neutral")
    s.add_argument("--rounds", type=int, default=300)
    s.add_argument("--seed", type=int, default=1)
    s.add_argument("--output")
    v = sp.add_parser("negative-control")
    v.add_argument("--rounds", type=int, default=1200)
    v.add_argument("--replicates", type=int, default=24)
    v.add_argument("--seed", type=int, default=91001)
    v.add_argument("--output", default="validation/negative-control.json")
    args = p.parse_args(argv)
    if args.cmd == "simulate":
        r = simulate_match(args.p0,args.p1,family=args.family,rounds=args.rounds,seed=args.seed)
        if args.output: Path(args.output).write_text(json.dumps(r,indent=2)+"\n")
        print(json.dumps({k:v for k,v in r.items() if k!="rounds_data"},indent=2)); return 0
    r = write_negative_control(args.output, rounds=args.rounds, replicates=args.replicates, seed=args.seed)
    print(json.dumps({"negative_control_confirmed":r["negative_control_confirmed"],"families":r["families"]},indent=2)); return 0 if r["negative_control_confirmed"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
