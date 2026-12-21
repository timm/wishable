#!/usr/bin/env -S python3 -B
# ch8/near.py : neighbours. How far apart two rows are; the rows most
# like this one; the kinds of rows there are. Wishes: "which rows are
# like this one?", "what kinds of rows are there?"
#   python3 near.py                the screen: chapter 7's, plus two
#   python3 near.py -row 0 -near   the same answers, without it
#   python3 near.py -kinds
import os, sys, glob                # find ../lib and earlier chapters
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{H}/../lib"] + sorted(glob.glob(f"{H}/../ch[0-9]"))
import random
import tui, nb, change
from collections import Counter
from nb import the

the.near, the.kinds = 5, 4          # how many neighbours; how many kinds

# -- model ----------------------------------------------------------------
def gap(m, at, a, b):
  "0..1: how far apart two cells of one column are. Unknown is far."
  if a == "?" or b == "?": return 1
  p, q = nb.place(m, at, a), nb.place(m, at, b)
  return a != b if p is None else abs(p - q)  # symbols: same, or not

def dist(m, a, b):
  "0..1: how far apart two rows are, over all the input columns."
  return (sum(gap(m, at, a[at], b[at]) ** 2 for at in m.xs)
          / len(m.xs)) ** .5

def near(m, row, k=None):
  "[(distance, train row)], nearest first: the k rows most like row."
  return sorted(((dist(m, row, r), r) for r in m.train),
                key=lambda z: z[0])[:k or the.near]

def vote(m, row):
  "(label, votes): the label most common among the nearest rows."
  return Counter(r[m.y] for _, r in near(m, row)).most_common(1)[0]

def kinds(m, k=None, rows=None):
  "Found groups: k rows far from each other, each with its nearest."
  rows = rows or m.train
  random.seed(the.seed); seeds = [random.choice(rows)]
  while len(seeds) < (k or the.kinds):
    seeds += [max(rows,
                  key=lambda r: min(dist(m, r, s) for s in seeds))]
  out = [[] for _ in seeds]
  for r in rows:
    out[min(range(len(seeds)),
            key=lambda j: dist(m, r, seeds[j]))] += [r]
  return out

# -- screen: this chapter's bits ------------------------------------------
def nearby(ui, d):
  "The train rows most like this one, and how they vote."
  m, row = ui.m, ui.row; label, n = vote(m, row)
  out = [(f"the {the.near} train rows most like this one:", tui.CYAN)]
  for far, r in near(m, row):
    diff = [nb.say(m, at, r[at]) for at in m.xs if r[at] != row[at]]
    out += [(f"  {far:.2f}  {str(r[m.y])[:16]:16} "
             f"{', '.join(diff[:2]) or 'same cells'}"
             f"{' ...' * (len(diff) > 2)}",
             tui.GREEN if r[m.y] == label else 0)]
  return out + [("", 0), (f"their vote: {label} ({n} of {the.near})", 0),
                (f"the card:   {d.best}", 0)]

def groups(ui, d):
  "The kinds of rows, found without looking at the class."
  m = ui.m
  gs = ui.__dict__.setdefault("kinds", None) or kinds(m)
  ui.kinds = gs; mine = near(m, ui.row, 1)[0][1]
  out = [(f"{len(gs)} kinds of rows (found; the class was not used):",
          tui.CYAN), ("  rows  commonest class        typical", 0)]
  for g in sorted(gs, key=len, reverse=True):
    label, n = Counter(r[m.y] for r in g).most_common(1)[0]
    typical = [nb.say(m, at, Counter(r[at] for r in g).most_common(1)
                      [0][0]) for at in m.ats[:2]]
    out += [(f"{' >'[mine in g]} {len(g):4}  {100 * n // len(g):3}%"
             f" {str(label)[:16]:16} {', '.join(typical)}",
             tui.GREEN if mine in g else 0)]
  return out + [("", 0), ("> marks the kind this row is nearest", 0)]

app = tui.extend(
  change.app, name="neighbours",
  views=[("near", nearby, "python3 near.py -row {i} -near", near),
         ("kinds", groups, "python3 near.py -kinds", kinds)])

# -- the same answers, without the screen ---------------------------------
def eg_near():
  "test row -row: the train rows most like it, and their vote"
  m = nb.model(); row = m.test[the.row]
  for far, r in near(m, row): print(f"  {far:.2f}  {r[m.y]}")
  print("vote:", vote(m, row)[0], " really:", row[m.y])

def eg_votes():
  "test rows: how often the neighbours' vote is right, v naive Bayes"
  m = nb.model()
  a = nb.score(m, lambda r: vote(m, r)[0])
  b = nb.score(m, lambda r: nb.classify(m.kl, r))
  print(f"neighbours {a.acc:.0%}, naive Bayes {b.acc:.0%},"
        f" always {a.most} {a.base:.0%}")

def eg_kinds():
  "the kinds of rows found: size, and the commonest class in each"
  m = nb.model()
  for g in sorted(kinds(m), key=len, reverse=True):
    label, n = Counter(r[m.y] for r in g).most_common(1)[0]
    print(f"  {len(g):4} rows  {100 * n // len(g):3}% {label}")

if __name__ == "__main__": tui.run(app, globals())
