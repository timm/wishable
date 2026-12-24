#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
# mylib.py : business questions, answered with enuf.lib alone.
# Two seeds for question 3 of chapter 1. Add your own test_ below.
#   python3 mylib.py -weightBands
#   python3 mylib.py -all
import types
from enuf.lib import EG, cli, csv, bisect, le, xval

def cars():
  "auto93: the header row, then 398 cars."
  rows = list(csv(EG)); return rows[0], rows[1:]

def test_weightBands():
  "Lot manager: 'under 2500 lbs is light, 3500 and up is heavy. Count.'"
  names, rows = cars(); at = names.index("Lbs-")
  cuts, n = [2500, 3500], [0, 0, 0]
  for r in rows: n[bisect(cuts, r[at], lt=le)] += 1
  for name, k in zip(["light", "medium", "heavy"], n):
    print(f"  {name:6} {k:3} cars  {'*' * (k // 10)}")

def test_halfLot():
  "Manager: 'if we only check half the lot, how far off is our mpg?'"
  names, rows = cars(); at = names.index("Mpg+")
  mean = lambda rs: sum(r[at] for r in rs) / len(rs)
  print(f"  whole lot: {mean(rows):.1f} mpg")
  got = sorted(round(mean(test), 1) for _, test in xval(rows, 10))
  print(f"  20 half-lots: {got[0]} .. {got[-1]} "
        f"(middle {got[len(got) // 2]})")

if __name__ == "__main__": cli(types.SimpleNamespace(), globals())
