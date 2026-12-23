#!/usr/bin/env -S python3 -B
# vim: set et ts=2 sw=2 sts=2 cc=75 :
# lib : tricks that know nothing about tables or settings
# (c) 2027 Tim Menzies <timm@ieee.org>, MIT license
import random, os, sys, types
BIG = 1E32

# -- Files ----------------------------------------------------------------
def coerce(s):
  "String to int, float or bool, if it looks like one; else stripped."
  for f in [int, float]:
    try: return f(s)
    except ValueError: pass
  return {"True": True, "False": False}.get(s, s.strip())

def cli(the, g):
  "-x runs eg_x() (-all runs each); -key value sets the.key; -h = help."
  egs = {k[3:]: f for k, f in g.items() if k.startswith("eg_")}
  args = sys.argv[1:] or ["-h"]
  while args:
    k = args.pop(0).lstrip("-")
    if k == "h":
      print((g.get("__doc__") or "").strip())
      for name, f in egs.items(): print(f"  -{name:8}{f.__doc__ or ''}")
    elif k == "all":
      for name, f in egs.items(): print("\n# " + name); f()
    elif f := egs.get(k): f()
    elif type(v := vars(the).get(k)) is bool: setattr(the, k, not v)
    elif k in vars(the) and args: setattr(the, k, coerce(args.pop(0)))
    else: sys.exit(f"unknown -{k} (try -h)")

def csv(f):
  "Yield each non-blank line of file f as a list of coerced cells."
  with open(os.path.expanduser(f), encoding="utf-8") as fp:
    for line in fp:
      if line := line.strip(): yield [coerce(x) for x in line.split(",")]

# -- Lists ----------------------------------------------------------------
def shuffle(xs):
  "A shuffled copy of xs; xs itself is left alone."
  xs = xs[:]; random.shuffle(xs); return xs

def xval(rows, repeats=20):
  "Yield shuffled (train, test) halves of rows, `repeats` times."
  for seed in range(repeats):
    random.seed(seed)
    rows = shuffle(rows); n = len(rows) // 2
    yield rows[:n], rows[n:]

def discretize(lst, bins=5):
  "(lo, hi) for up to `bins` equal-frequency bins, -BIG to BIG; skips '?'."
  lst = sorted(v for v in lst if v != "?")
  cuts = sorted(set(lst[::max(1, len(lst) // bins)][:bins]))[1:]
  return list(zip([-BIG] + cuts, cuts + [BIG]))

# -- Tests ----------------------------------------------------------------
EG = "~/gits/moot/optimize/misc/auto93.csv"      # a small example file

def eg_coerce():
  "Strings become int, float or bool; anything else is stripped."
  got = [coerce(s) for s in ["1", "2.5", "True", " a "]]
  assert got == [1, 2.5, True, "a"]

def eg_csv():
  "Print the first rows of a csv file; numbers arrive as numbers."
  rows = list(csv(EG))
  for row in rows[:3]: print(" ", row)
  assert len(rows) == 399 and type(rows[1][0]) is int

def eg_xval():
  "Each split is two halves that, together, hold every row once."
  xs = list(range(21))
  for train, test in xval(xs, 5):
    assert len(train) == 10 and sorted(train + test) == xs

def eg_cuts():
  "Bins run from -BIG to BIG; each starts where the last one ended."
  bins = discretize(list(range(100)) + ["?"], 4)
  print(" ", bins)
  assert len(bins) == 4 and bins[0][0] == -BIG and bins[-1][1] == BIG
  assert all(a[1] == b[0] for a, b in zip(bins, bins[1:]))

if __name__ == "__main__": cli(types.SimpleNamespace(), globals())
