#!/usr/bin/env -S python3 -B
# ch9/ezql.py : EZQL, a small query language. No parser: each query is
# one call to q(), and each clause is an optional argument. Fill in
# the arguments and you have said the query.
#   python3 ezql.py                 the screen: chapter 8's, plus one
#   python3 ezql.py -row 0 -ezql    the same answers, without it
import os, sys, glob                # find ../lib and earlier chapters
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{H}/../lib"] + sorted(glob.glob(f"{H}/../ch[0-9]"))
import random
import tui, nb, near
from bisect import bisect_left, bisect_right
from collections import Counter
from types import SimpleNamespace as o
from nb import the

# -- model: the verbs -----------------------------------------------------
def q(m, src=None, where=None, near_=None, sort=None, some=None,
      first=None, last=None, select=None, fold=None):
  "SELECT select FROM src WHERE . NEAR . SORT BY . SOME . FIRST . LAST ."
  rows = list(m.train if src is None else src)
  if where: rows = [r for r in rows if where(r)]
  if near_: rows = sorted(rows, key=lambda r: near.dist(m, near_, r))
  if sort:  rows = sorted(rows, key=sort)
  if some:  rows = random.sample(rows, min(some, len(rows)))
  if first: rows = rows[:first]
  if last:  rows = rows[-last:]
  if select is None: return rows
  out = [select(r) for r in rows]
  return fold(out) if fold else out

def versus(m, a, b, top=3):
  "a VERSUS b: the ranges common in rows a and rare in rows b, ranked."
  def share(rows):
    n = Counter((at, r[at]) for r in rows for at in m.xs if r[at] != "?")
    return {k: v / len(rows) for k, v in n.items()}
  sa, sb = share(a), share(b)
  return sorted((o(gain=p - sb.get(k, 0), at=k[0], v=k[1])
                 for k, p in sa.items()),
                key=lambda z: -z.gain)[:top]

def same(a, b, cliff=.195, ks=1.36):
  "SAME a b: are two lists of numbers too alike to tell apart?"
  a, b = sorted(a), sorted(b); n, k = len(a), len(b)
  gt = sum(bisect_left(b, x) for x in a)           # pairs where a > b
  lt = sum(k - bisect_right(b, x) for x in a)      # pairs where a < b
  d = max(abs(bisect_right(a, x) / n - bisect_right(b, x) / k)
          for x in a + b)                          # biggest cdf gap
  return (abs(gt - lt) / (n * k) <= cliff or
          d * (n * k / (n + k)) ** .5 <= ks)

def group(m, rows=None, into=None):
  "GROUP rows INTO k: kinds of rows, found without the class."
  return near.kinds(m, into, rows)

def label(m, rows):
  "LABEL rows: ask someone for the truth. The only verb that costs."
  return [r[m.y] for r in rows]

def mode(xs):
  "A fold: the commonest of xs."
  return Counter(xs).most_common(1)[0][0]

def klass(m, kl=None):
  "For SELECT: a row's class. Given kl, for WHERE: is its class kl?"
  return lambda r: r[m.y] == kl if kl else r[m.y]

# -- model: the idioms. Each is one or two queries ------------------------
def predict(m, row, k=5):
  "SELECT class FROM train NEAR row FIRST k"
  return q(m, near_=row, first=k, select=klass(m), fold=mode)

def describe(m, k=4):
  "GROUP train INTO k                 (then fold each: size, class)"
  return sorted(((len(g), mode(label(m, g))) for g in group(m, into=k)),
                reverse=True)

def explain(m, a, b):
  "(train WHERE class = a) VERSUS (train WHERE class = b)"
  return versus(m, q(m, where=klass(m, a)), q(m, where=klass(m, b)))

def change(m, row, want):
  "(train WHERE class = want NEAR row FIRST 1) VERSUS row"
  return versus(m, q(m, where=klass(m, want), near_=row, first=1), [row])

def check(m, a, b):
  "SAME (fit of class a) (fit of class b)"
  fit = lambda r: nb.fit(m, r)
  return same(q(m, where=klass(m, a), select=fit),
              q(m, where=klass(m, b), select=fit))

def odd(m, row):
  "SELECT fit FROM train SORT BY fit       (where does row sit?)"
  fits = q(m, select=lambda r: nb.fit(m, r), fold=sorted)
  return bisect_right(fits, nb.fit(m, row)) / len(fits)

def ask(m, n=1):
  "LABEL FIRST n OF (test SORT BY doubt)"
  def sure(r): ps = nb.probs(m, r); return ps[0][0] - ps[1][0]
  return label(m, q(m, src=m.test, sort=sure, first=n))

# -- screen: this chapter's bits ------------------------------------------
def answers(m, row, want=None):
  "[(idiom, its answer as text)] for this row: every idiom, run."
  a = nb.classify(m.kl, row)
  b = want or next(k for k in m.kl if k != a)
  say = lambda zs: ", ".join(nb.say(m, z.at, z.v) for z in zs)
  return [(predict, predict(m, row)),
          (describe, " ".join(str(n) for n, _ in describe(m)) + " rows"),
          (explain, say(explain(m, a, b)[:2])),
          (change, say(change(m, row, b)[:2]) or "nothing"),
          (check, "same" if check(m, a, b) else "different"),
          (odd, f"fits better than {odd(m, row):.0%}"),
          (ask, f"told: {ask(m)[0]}")]

def ezql(ui, d):
  "Each idiom as a query, and its answer for this row."
  out = []
  for f, ans in answers(ui.m, ui.row, getattr(ui, "want", None)):
    out += [(f"{f.__name__:9}{f.__doc__.split('  ')[0]}", tui.CYAN),
            (f"{'':9}= {ans}", 0)]
  return out

app = tui.extend(
  near.app, name="ezql",
  views=[("ezql", ezql, "python3 ezql.py -row {i} -ezql", q)])

# -- the same answers, without the screen ---------------------------------
def eg_ezql():
  "test row -row: every idiom as a query, and its answer"
  m = nb.model()
  for f, ans in answers(m, m.test[the.row]):
    print(f"{f.__name__:9}{f.__doc__}\n{'':9}= {ans}")

def eg_same():
  "same: two samples of one list (same), then one shifted (different)"
  random.seed(the.seed); a = [random.gauss(10, 2) for _ in range(40)]
  b = [random.gauss(10, 2) for _ in range(40)]
  print(same(a, b), same(a, [x + 3 for x in b]))

if __name__ == "__main__": tui.run(app, globals())
