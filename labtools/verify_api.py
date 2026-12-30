#!/usr/bin/env python3
"""Bounded local-only functional security checks for the supplied training service."""
import argparse
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

CASES = [
    ("health", "/health", "", 200, 200),
    ("viewer_public", "/report?case=1", "viewer-lab-token", 200, 200),
    ("viewer_restricted", "/report?case=2", "viewer-lab-token", 200, 403),
    ("no_token_restricted", "/report?case=2", "", 200, 403),
    ("owner_restricted", "/report?case=2", "owner-lab-token", 200, 200),
    ("quote_normal", "/quote?units=5", "", 200, 200),
    ("quote_negative", "/quote?units=-3", "", 200, 400),
    ("quote_zero", "/quote?units=0", "", 200, 400),
    ("quote_high", "/quote?units=51", "", 200, 400),
    ("quote_text", "/quote?units=invalid", "", 400, 400),
]

def run(mode, port):
    results=[]
    for name,path,token,baseline,hardened in CASES:
        req=Request(f"http://127.0.0.1:{port}{path}")
        if token: req.add_header("X-Lab-Token",token)
        try:
            with urlopen(req, timeout=3) as resp:
                observed=resp.status
                body=json.loads(resp.read().decode())
        except HTTPError as e:
            observed=e.code
            body=json.loads(e.read().decode())
        expected=baseline if mode=="baseline" else hardened
        results.append({"test":name,"expected":expected,"observed":observed,"pass":observed==expected,"response":body})
    return results

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--mode",choices=["baseline","hardened"],required=True)
    p.add_argument("--port",type=int,default=8765)
    p.add_argument("--out",default="results/api_checks.json")
    a=p.parse_args()
    data=run(a.mode,a.port)
    out=Path(a.out); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps({"mode":a.mode,"tests":data},indent=2))
    for r in data: print(f"{r['test']}: HTTP {r['observed']} (expected {r['expected']}) {'PASS' if r['pass'] else 'FAIL'}")
    print(f"{sum(r['pass'] for r in data)}/{len(data)} cases matched; saved {out}")
    raise SystemExit(0 if all(r['pass'] for r in data) else 1)
