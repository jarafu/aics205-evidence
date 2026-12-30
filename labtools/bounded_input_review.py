#!/usr/bin/env python3
"""Closed-list input tests against local synthetic service. No scanning or discovery."""
import argparse
import csv
from urllib.parse import quote
from urllib.request import urlopen
from urllib.error import HTTPError
from pathlib import Path

VALUES = ["-2", "0", "1", "2", "50", "51", "not-an-integer", "999"]

def review(port):
    rows=[]
    for raw in VALUES:
        url=f"http://127.0.0.1:{port}/quote?units={quote(raw)}"
        try:
            with urlopen(url,timeout=3) as resp: status=resp.status
        except HTTPError as e: status=e.code
        rows.append({"input":raw,"http_status":status,"accepted":status==200})
    return rows

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8765);p.add_argument("--out",default="results/bounded_inputs.csv");a=p.parse_args()
    rows=review(a.port)
    output=Path(a.out); output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('w',newline='') as f:
        w=csv.DictWriter(f, fieldnames=['input','http_status','accepted']);w.writeheader();w.writerows(rows)
    for r in rows: print(f"{r['input']}: HTTP {r['http_status']}")
    print(f"Saved {output}")
