#!/usr/bin/env -S python3 -B
# nb.py : naive bayes, its scorecard, and services that answer wishes:
# classify, how sure, is it strange, trust, why, what to ask next, what
# would flip it, what should the group change. No screen here: each
# chapter's file (../chN/) draws one, with tui.py.
#   python3 nb.py -h                         every command and setting
#   python3 nb.py -file ../data/car.csv -acc -card
# Data: a csv; row 1 names the columns. Upper case = number. A name
# ending in "!" is the class; "+" or "-" a goal; "X" skips the column.
import math, os, random, sys
from bisect import bisect_right
from collections import Counter
from itertools import combinations
from types import SimpleNamespace as o
from cli import cli, coerce

# -- the : settings (-key value changes one) ------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
the = o(file=os.path.join(HERE, "../data/diabetes.csv"),
        seed=1, bins=7, m=2, test=.5,
        top=8, beam=10, k=3, gap=.15,
        row=0, want="",                # for the services' commands
        where="",                      # a filter, e.g. "AGE=50 sex=male"
        strange=.05, close=.1, few=5)  # when to doubt (see trust)

# -- Num, Sym : columns summarize values (from enuf.py) -------------------
Sym = dict                               # a symbol column: {value: count}
Num = lambda: (0, 0, 0)                  # a number column: (n, mean, m2)

def Col(s): return (Num if s[0].isupper() else Sym)()

def welford(num, v):
  n, mu, m2 = num
  n += 1; d = v - mu; mu += d / n
  return n, mu, m2 + d * (v - mu)

def add(i, v):
  if v == "?": return i
  match i:
    case dict()      : i[v] = i.get(v, 0) + 1
    case (n, mu, m2) : return welford(i, v)
    case o(rows=_)   : # needed for Tbl, defined below
      i.rows += [v]
      i.cols.all = [add(c, x) for c, x in zip(i.cols.all, v)]
  return i

# -- Tbl : tables store rows, summarized into cols ------------------------
def Tbl(src):
  src = iter(src); names = next(src)
  i = o(rows=[], cols=o(names=names, all=[], x=[], y={}, klass=None))
  for at, s in enumerate(names):
    i.cols.all += [Col(s)]
    if s[-1] not in "+-!X": i.cols.x += [at]
    if s[-1] in "+-": i.cols.y[at] = s[-1] != "-"
    if s[-1] == "!": i.cols.klass = at
  for row in src: add(i, row)
  return i

def csv(f):
  with open(os.path.expanduser(f), encoding="utf-8") as fp:
    for line in fp:
      if line := line.strip(): yield [coerce(x) for x in line.split(",")]

def clone(tbl): return Tbl([tbl.cols.names])

# -- bins : ranges of each column -----------------------------------------
def borders(col, xs, n):
  "Up to n bin edges for a number column; none for symbols."
  xs = [] if type(col) is Sym else sorted(x for x in xs if x != "?")
  return list(dict.fromkeys(xs[j * len(xs) // n] for j in range(n) if xs))

def bin(bs, x):
  "The border that starts x's bin (symbols are their own bin)."
  return x if (x == "?" or not bs) else bs[max(0, bisect_right(bs, x) - 1)]

def discretize(t):
  "A copy of t, each x cell swapped for its bin: so every x is a Sym."
  bins = {at: borders(t.cols.all[at], [r[at] for r in t.rows], the.bins)
          for at in t.cols.x}
  names = [s[0].lower() + s[1:] if at in bins else s
           for at, s in enumerate(t.cols.names)]
  d = Tbl([names] + [[bin(bins.get(at), v) for at, v in enumerate(r)]
                     for r in t.rows])
  d.raw, d.bins = t, bins | {t.cols.klass: []}   # the class: no bins
  return d

def cond(name, lo, bs):
  "A range as text: a bin runs from its border up to (not incl.) the next."
  if not bs: return f"{name}={lo}"
  hi = bs[bs.index(lo) + 1] if lo != bs[-1] else None
  if hi is None: return f"{name}>={lo:.4g}"
  if lo == bs[0]: return f"{name}<{hi:.4g}"
  return f"{lo:.4g}<={name}<{hi:.4g}"

# -- cells : what a row knows ---------------------------------------------
def _partial(tbl, d):
  "A full row from {name: value}; every other cell is '?'."
  row = ["?"] * len(tbl.cols.names)
  for name, v in d.items(): row[tbl.cols.names.index(name)] = v
  return row

def cells(tbl, row, ats=None):
  "(at, col, v) for every known value; row is a list, or a dict of names."
  row = row if type(row) is list else _partial(tbl, row)
  for at in tbl.cols.x if ats is None else ats:
    if (v := row[at]) != "?": yield at, tbl.cols.all[at], v

# -- nb : naive bayes, one table per class --------------------------------
def like(sym, v, prior):
  "One cell: how likely is v in this column? (an m-estimate)"
  return (sym.get(v, 0) + the.m * prior) / (sum(sym.values()) + the.m)

def likes(t, row, n, nh):
  "One class: log prior + the log like of every known cell."
  prior = (len(t.rows) + 1) / (n + nh)
  return math.log(prior) + sum(math.log(like(c, v, prior))
                               for _, c, v in cells(t, row))

def nb(tbl, rows):
  "One table per class."
  out = {}
  for r in rows: add(out.setdefault(r[tbl.cols.klass], clone(tbl)), r)
  return out

def classify(klasses, row):
  "All classes: the one that likes this row best."
  n, nh = sum(len(t.rows) for t in klasses.values()), len(klasses)
  return max(klasses, key=lambda kl: likes(klasses[kl], row, n, nh))

def others(klasses, kl): return [t for k, t in klasses.items() if k != kl]

# -- why : which cells voted for the winner -------------------------------
def why(klasses, row, a=None, b=None):
  "Each known cell's vote: + for class a, - for b (default: the top two)."
  n, nh = sum(len(t.rows) for t in klasses.values()), len(klasses)
  score = lambda kl: likes(klasses[kl], row, n, nh)
  top = sorted(klasses, key=score, reverse=True)
  a = next(k for k in top if k != b) if a is None else a
  b = next(k for k in top if k != a) if b is None else b
  ta, tb = klasses[a], klasses[b]
  pa, pb = [(len(t.rows) + 1) / (n + nh) for t in (ta, tb)]
  w = lambda t, at, v, p: like(t.cols.all[at], v, p)
  votes = sorted(((math.log(w(ta, at, v, pa) / w(tb, at, v, pb)), at, v)
                  for at, _, v in cells(ta, row)), reverse=True)
  return a, b, votes

# -- card : naive bayes as a scorecard of points to add up ----------------
# All of, and only, Mozina et al. 2004 (nomograms): each range of each
# column gets points (a log odds ratio). The log odds of a class = its
# base + the points of the row's cells. One column at a time: no
# column choice, no combinations of ranges (those come after).
def points(t, rest, at, lo):
  "Log odds ratio: how much this range favours t's class over the rest."
  nb, nr = len(t.rows), sum(len(u.rows) for u in rest)
  prior = nb / (nb + nr)
  b = like(t.cols.all[at], lo, prior)
  r = (sum(u.cols.all[at].get(lo, 0) for u in rest)
       + the.m * (1 - prior)) / (nr + the.m)
  return math.log(b / (r + 1e-32))

def card(klasses, ats):
  "The scorecard for columns ats: per class, a base + each range's points."
  n = sum(len(t.rows) for t in klasses.values())
  out = o(klasses=klasses, ats=ats, base={}, pts={})
  for kl, t in klasses.items():
    rest = others(klasses, kl)
    out.base[kl] = math.log((len(t.rows) + 1) / (n - len(t.rows) + 1))
    out.pts[kl] = {(at, lo): points(t, rest, at, lo) for at in ats
                   for u in klasses.values() for lo in u.cols.all[at]}
  return out

def scores(card, row):
  "Each class's log odds: its base + the points of the row's cells."
  return {kl: card.base[kl] + sum(card.pts[kl].get((at, row[at]), 0)
                                  for at in card.ats)
          for kl in card.klasses}

def carded(card, row):
  "The class the scorecard scores highest."
  s = scores(card, row); return max(s, key=s.get)

def whole(p):
  "Points as people see them: 10 * log odds ratio (+7 = twice as likely)."
  return round(10 * p)

def tint(p, top, w):
  "A weight as text: red against, green for; bold if strong, dim if weak."
  s = f"{whole(p):+{w}d}"
  if not os.isatty(1): return s             # no colour in files, pipes
  look = 1 if abs(p) > top / 2 else 2 if abs(p) < top / 10 else 22
  return f"\033[{look};{31 if p < 0 else 32}m{s}\033[0m"

def show(tbl, card, bins, w=8):
  "Per class, two lines per column: its ranges, then their points."
  kls = card.klasses; size = lambda kl: len(kls[kl].rows)
  if len(kls) == 2: kls = [min(kls, key=size)]  # 2 classes: the rarer
  nw = max(len(tbl.cols.names[at]) for at in card.ats) + 1
  for kl in kls:                     # points = 10 * log odds ratio, whole
    pts = lambda at, lo: card.pts[kl].get((at, lo), 0)
    top = max(map(abs, card.pts[kl].values())) or 1
    print(f"\n{kl}: base {whole(card.base[kl]):+d}")
    for at in card.ats:              # numbers in bin order; else by points
      los = bins[at] or sorted(tbl.cols.all[at],
                               key=lambda lo: pts(at, lo))
      fmt = ".4g" if bins[at] else ""
      print(f"{tbl.cols.names[at]:{nw}}" +
            "".join(f"{lo:>{w}{fmt}}" for lo in los))
      print(" " * nw + "".join(tint(pts(at, lo), top, w) for lo in los))
  sums = range(-40, 41, 10)          # the paper's bottom axis, as a table
  print("\nbase + one per column    =", *[f"{z:+4d}" for z in sums])
  print("            so P(class) is =",
        *[f"{1 / (1 + math.exp(-z / 10)):4.2f}" for z in sums])

# -- top : (our extension) which columns go on the card -------------------
# Not in the paper. Rank a column by its best range: cover * gain^2.
def power(t, rest, at, lo):
  "cover * gain^2: gain = precision's rise over the base rate (0..1)."
  nb, nr = len(t.rows), sum(len(u.rows) for u in rest)
  b = t.cols.all[at].get(lo, 0)
  r = sum(u.cols.all[at].get(lo, 0) for u in rest)
  base = nb / (nb + nr)
  if not b or base == 1: return 0
  gain = max(0, (b / (b + r) - base) / (1 - base))
  return b / nb * gain ** 2

def tops(tbl, klasses):
  "The `top` columns whose best range (for any class) has most power."
  s = {}
  for kl, t in klasses.items():
    for at in tbl.cols.x:
      for lo in t.cols.all[at]:
        s[at] = max(s.get(at, 0), power(t, others(klasses, kl), at, lo))
  return sorted(tbl.cols.x, key=lambda at: -s.get(at, 0))[:the.top]

# -- audit : (our extension) check conjunctions of ranges -----------------
# Not in the paper. Points assume columns are independent, so compare
# the card's sum with the counted rows for pairs and triples of ranges.
def audit(tbl, card, rows):
  "Where adding points misleads: the card says one P, the rows another."
  out, y, enough = [], tbl.cols.klass, len(rows) ** .5
  for kl, t in card.klasses.items():
    rest = others(card.klasses, kl)
    good = sorted(((at, lo) for at in card.ats for lo in t.cols.all[at]),
                  key=lambda x: -power(t, rest, *x))[:the.beam]
    for n in range(2, the.k + 1):
      for rs in combinations(good, n):
        if len({at for at, _ in rs}) < n: continue      # one per column
        hit = [r[y] == kl for r in rows
               if all(r[at] == lo for at, lo in rs)]
        if len(hit) < enough: continue
        z = card.base[kl] + sum(card.pts[kl][x] for x in rs)
        says, data = 1 / (1 + math.exp(-z)), sum(hit) / len(hit)
        if abs(says - data) >= the.gap:
          out += [o(kl=kl, ranges=rs, says=says, data=data, n=len(hit))]
  return sorted(out, key=lambda c: -abs(c.says - c.data))

# -- eval : train:test splits, cross-validation ---------------------------
def trainTest(rows, test=None):
  "Shuffled rows, split: the last `test` fraction is for testing."
  rows = rows[:]; random.shuffle(rows)
  cut = int(len(rows) * (1 - (the.test if test is None else test)))
  return rows[:cut], rows[cut:]

def data():
  "The csv as a binned table (bins over all rows, before any split)."
  random.seed(the.seed); return discretize(Tbl(csv(the.file)))

def load():
  t = data(); return t, *trainTest(t.rows)

def xval(rows, repeats=5, folds=2):
  "5x2 cross-validation: each repeat shuffles, then each half tests."
  for _ in range(repeats):
    rows = rows[:]; random.shuffle(rows); n = len(rows) // folds
    for j in range(folds):
      yield rows[:j * n] + rows[(j + 1) * n:], rows[j * n:(j + 1) * n]

# -- services : all a dialog (nbtui.py) may ask; data out, no printing ----
# A dialog should need nothing else from this file. Points are `whole`.
def model():
  "Learn from the train rows: class tables, scorecard, caveats, fits."
  t = data(); train, test = trainTest(t.rows); kl = nb(t, train)
  m = o(t=t, kl=kl, train=train, test=test, y=t.cols.klass,
        card=card(kl, tops(t, kl)), names=t.raw.cols.names, xs=t.cols.x,
        klasses=list(kl))
  m.ats = m.card.ats                 # the card's columns, strongest first
  m.bad = audit(t, m.card, train)    # every caveat
  m.fits = sorted(fit(m, r) for r in train)
  return m

def about(m):
  "Sizes: rows to learn from and to test, columns, rows per class."
  return o(train=len(m.train), test=len(m.test), cols=len(m.t.cols.x),
           card=len(m.ats),
           sizes={k: len(t.rows) for k, t in m.kl.items()})

def ranges(m, at):
  "A column's ranges: bins in order, or symbols sorted as text."
  return m.t.bins[at] or sorted(m.t.cols.all[at], key=str)

def say(m, at, v):
  "A cell as text, e.g. PLAS>=158 (or PLAS=? if unknown)."
  return f"{m.names[at]}=?" if v == "?" else cond(m.names[at], v,
                                                  m.t.bins[at])

def span(m, at, v):
  "A cell's value, short: 123..136, >=158, <90, or a symbol."
  bs = m.t.bins[at]
  if v == "?" or not bs: return str(v)
  hi = bs[bs.index(v) + 1] if v != bs[-1] else None
  if hi is None: return f">={v:.4g}"
  return f"<{hi:.4g}" if v == bs[0] else f"{v:.4g}..{hi:.4g}"

def place(m, at, v):
  "0..1: where a cell sits in its column's ranges. None for symbols."
  bs = m.t.bins[at]
  return bs.index(v) / max(1, len(bs) - 1) if bs else None

def cell(m, at, s):
  "Typed text as one of column at's ranges; None if it is not one."
  v, bs = coerce(s), m.t.bins[at]
  if v == "?": return v
  if bs: return bin(bs, v) if type(v) in (int, float) else None
  return v if v in m.t.cols.all[at] else None

def pts(m, kl, at, v):
  "The points cell (at, v) gives class kl (0 if unknown)."
  return whole(m.card.pts[kl].get((at, v), 0))

def column(m, at, kl):
  "[(range, points for kl)] for one column, and the card's largest."
  return ([(lo, pts(m, kl, at, lo)) for lo in ranges(m, at)],
          max(map(abs, map(whole, m.card.pts[kl].values()))) or 1)

def stats(m, at):
  "[(range, {class: count})] for one column."
  return [(lo, {kl: t.cols.all[at].get(lo, 0) for kl, t in m.kl.items()})
          for lo in ranges(m, at)]

def chances(m, row):
  "[(P, class)], best first: naive Bayes' own P (not the card's)."
  n, nh = len(m.train), len(m.kl)
  ls = {kl: likes(t, row, n, nh) for kl, t in m.kl.items()}
  top = max(ls.values())
  e = {kl: math.exp(l - top) for kl, l in ls.items()}
  return sorted(((p / sum(e.values()), kl) for kl, p in e.items()),
                reverse=True)

def score(m, guess):
  "How good is guess(row) on the test rows, against the majority class?"
  real = [r[m.y] for r in m.test]; got = [guess(r) for r in m.test]
  most = Counter(r[m.y] for r in m.train).most_common(1)[0][0]
  return o(acc=sum(map(lambda a, b: a == b, real, got)) / len(real),
           base=sum(a == most for a in real) / len(real), most=most,
           table=Counter(zip(real, got)))

def probs(m, row):
  "[(P, class)], best first: the card's P for each class v the rest."
  return sorted(((1 / (1 + math.exp(-z)), kl)
                 for kl, z in scores(m.card, row).items()), reverse=True)

def ask(m, row):
  "[(spread, at)]: unknown columns, the most worth knowing first."
  def spread(at):
    return max(max(ps) - min(ps) for kl in m.kl
               for ps in [[p for _, p in column(m, at, kl)[0]]])
  return sorted(((spread(at), at) for at in m.ats if row[at] == "?"),
                reverse=True)

def fit(m, row):
  "How well the best class likes this row, per known cell."
  n, nh = len(m.train), len(m.kl)
  return (max(likes(t, row, n, nh) for t in m.kl.values())
          / (1 + sum(1 for _ in cells(m.t, row))))

def odd(m, row):
  "0..1: the share of rows that fit worse than this one (low = strange)."
  return bisect_right(m.fits, fit(m, row)) / len(m.fits)

def caveats(m, row, kl=None):
  "The audit's caveats that this row matches (for class kl, if given)."
  return [c for c in m.bad if kl in (None, c.kl)
          and all(row[at] == lo for at, lo in c.ranges)]

def trust(m, row):
  "Why doubt this row's verdict: [(reason, detail)]. Empty = no reason."
  ps = probs(m, row); gap = ps[0][0] - ps[1][0]; rare = odd(m, row)
  return ([("strange", rare)] * (rare < the.strange) +   # unlike the rows
          [("close", gap)] * (gap < the.close) +         # nearly a tie
          [("caveat", c) for c in caveats(m, row)])      # card v rows

def verdict(m, row, want=None):
  "The card's call on a row, and all a dialog shows about it."
  ps = probs(m, row); best = ps[0][1]
  return o(ps=ps, best=best, real=row[m.y],
           want=want if want in m.kl else ps[1][1],      # else the rival
           base=whole(m.card.base[best]),
           sum=whole(scores(m.card, row)[best]),
           asks=ask(m, row), odd=odd(m, row), doubts=trust(m, row))

def whys(m, row, a=None, b=None):
  "why(), in whole points: (a, b, [(points, at, v)])."
  a, b, votes = why(m.kl, row, a, None if b == a else b)
  return a, b, [(whole(w), at, v) for w, at, v in votes]

def changes(m, row, want, locked=()):
  "[(gain, at, old, new)]: per unlocked column, its best move for want."
  out = []
  for at in m.ats:
    if at in locked: continue
    new = max(ranges(m, at), key=lambda lo: pts(m, want, at, lo))
    gain = pts(m, want, at, new) - pts(m, want, at, row[at])
    if gain > 0: out += [(gain, at, row[at], new)]
  return sorted(out, reverse=True, key=lambda x: x[0])

def flip(m, row, want, locked=()):
  "Fewest moves (biggest first) that make want the card's top class."
  row, used = row[:], []
  for gain, at, old, new in changes(m, row, want, locked):
    if carded(m.card, row) == want: break
    row[at] = new; used += [(gain, at, old, new)]
  seen = sum(all(r[at] == new for _, at, _, new in used) for r in m.train)
  return o(moves=used, row=row, ok=carded(m.card, row) == want,
           seen=seen, few=seen < the.few, bad=caveats(m, row, want))

def plan(m, have, want, locked=()):
  "Over the rows labelled have: how many can flip to want, and how."
  if have == want:                   # then plan from the biggest other
    have = max((k for k in m.kl if k != want),
               key=lambda k: len(m.kl[k].rows))
  rows, n, tally = m.kl[have].rows, 0, Counter()
  for r in rows:
    f = flip(m, r, want, locked)
    if f.ok and f.moves:
      n += 1; tally.update((at, new) for _, at, _, new in f.moves)
  return o(have=have, rows=len(rows), flipped=n, moves=tally.most_common())

def called(m, row):
  "The card's label for a row (from chapter 5 on, the verdict)."
  return carded(m.card, row)

def marks(m, rows=None):
  "[True, False..]: did the card get each row (default: test) right?"
  return [carded(m.card, r) == r[m.y]
          for r in (m.test if rows is None else rows)]

# -- eg : commands: -x runs eg_x (see cli.py) -----------------------------
def eg_acc():
  "train on some rows, test on the rest: accuracy vs the majority class"
  t, train, test = load(); kl = nb(t, train)
  acc = sum(classify(kl, r) == r[t.cols.klass] for r in test) / len(test)
  most = Counter(r[t.cols.klass] for r in train).most_common(1)[0][0]
  base = sum(r[t.cols.klass] == most for r in test) / len(test)
  print(f"{os.path.basename(the.file)}: nb {100 * acc:.0f}%"
        f"  majority {100 * base:.0f}%"
        f"  ({len(train)} train, {len(test)} test)")

def eg_xval():
  "5x2 cross-validation: accuracy of nb, its scorecard, the majority class"
  t = data(); y = t.cols.klass
  accs, cards, bases = [], [], []
  pct = lambda f, rows: 100 * sum(f(r) == r[y] for r in rows) / len(rows)
  for train, test in xval(t.rows):
    kl = nb(t, train); c = card(kl, tops(t, kl))
    most = Counter(r[y] for r in train).most_common(1)[0][0]
    accs += [pct(lambda r: classify(kl, r), test)]
    cards += [pct(lambda r: carded(c, r), test)]
    bases += [pct(lambda r: most, test)]
  sd = lambda xs: (sum((x - sum(xs) / len(xs)) ** 2 for x in xs)
                   / (len(xs) - 1)) ** .5
  print(f"{os.path.basename(the.file):30} nb {sum(accs) / 10:5.1f} "
        f"({sd(accs):4.1f})  card {sum(cards) / 10:5.1f} "
        f"({sd(cards):4.1f})  majority {sum(bases) / 10:5.1f}")

def eg_card():
  "the scorecard, then caveats: where its sums and the rows disagree"
  t = data(); kl = nb(t, t.rows)
  c = card(kl, tops(t, kl)); show(t.raw, c, t.bins)
  say = lambda at, lo: cond(t.raw.cols.names[at], lo, t.bins[at])
  bad = audit(t, c, t.rows)
  print(f"\ncaveats: {len(bad)} (card v rows differ by >= {the.gap})")
  for x in bad[:10]:
    print(f"  {x.kl}: says {x.says:.2f}, rows {x.data:.2f} (n={x.n})  " +
          " and ".join(say(at, lo) for at, lo in x.ranges))

def eg_why():
  "why nb called the first test row what it did"
  t, train, test = load(); kl = nb(t, train); r = test[0]
  say = lambda at, v: cond(t.raw.cols.names[at], v, t.bins[at])
  a, b, votes = why(kl, r)
  print(f"{a} over {b} (really {r[t.cols.klass]}):")
  for w, at, v in votes: print(f"  {w:+6.2f}  {say(at, v)}")
  for c in kl:                       # then, briefly, every other class
    if c in (a, b): continue
    votes = why(kl, r, a, c)[2]
    print(f"{a} over {c}: {sum(w for w, _, _ in votes):+.1f}",
          *[f"{say(at, v)} {w:+.1f}" for w, at, v in votes[:3]], sep=", ")

def eg_partial():
  "classify from only the first two x columns of the first test row"
  t, train, test = load(); kl = nb(t, train)
  d = {t.cols.names[at]: test[0][at] for at in t.cols.x[:2]}
  print(d, "=>", classify(kl, d))

def _row():
  "For the services' commands: model, test row the.row, its verdict."
  m = model(); r = m.test[the.row]; return m, r, verdict(m, r, the.want)

def eg_probs():
  "test row -row: the card's P for each class, and how typical it is"
  m, r, v = _row()
  for p, kl in v.ps: print(f"  {p:.2f}  {kl}")
  print(f"really {v.real}; "
        f"fits better than {100 * v.odd:.0f}% of rows")

def eg_trust():
  "test row -row: reasons to doubt its verdict (none = no reason found)"
  m, r, v = _row()
  print(f"row {the.row} called {v.best}: {len(v.doubts)} doubts")
  for reason, x in v.doubts:
    print(f"  {reason:8}", x if reason != "caveat" else
          f"{x.kl}: card {x.says:.2f}, rows {x.data:.2f} (n={x.n}) " +
          " and ".join(say(m, at, lo) for at, lo in x.ranges))

def eg_ask():
  "test row -row, its top 3 columns unknown: which to find out first"
  m, r, _ = _row(); r = r[:]
  for at in m.ats[:3]: r[at] = "?"
  for spread, at in ask(m, r): print(f"  {spread:4}  {m.names[at]}")

def eg_change():
  "test row -row: the fewest changes that would make it class -want"
  m, r, v = _row(); f = flip(m, r, v.want)
  print(f"row {the.row} to {v.want}: "
        f"{'flips' if f.ok else 'does not flip'}"
        f" ({f.seen} rows have these values; {len(f.bad)} caveats)")
  for gain, at, old, new in f.moves:
    print(f"  {gain:+4}  {say(m, at, old)}  ->  {span(m, at, new)}")

def eg_plan():
  "over the rows of test row -row's class: what most often reaches -want"
  m, r, v = _row(); p = plan(m, v.best, v.want)
  print(f"{p.have} to {v.want}: {p.flipped} of {p.rows} rows can flip:")
  for (at, new), k in p.moves[:8]: print(f"  {k:5}  {say(m, at, new)}")

def eg_marks():
  "learn from the train rows; the card's accuracy on the test rows"
  m = model(); ok = marks(m)
  print(f"{sum(ok)} of {len(ok)} test rows right "
        f"({100 * sum(ok) / len(ok):.0f}%)")

if __name__ == "__main__": cli(the, globals())
