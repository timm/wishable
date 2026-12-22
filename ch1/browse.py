#!/usr/bin/env -S python3 -B
# ch1/browse.py : a data browser. No learner here: the screen counts,
# and the human does the thinking.
# Wish: "what is in this data?"
#   python3 browse.py                    the screen
#   python3 browse.py -classes           the same counts, without it
#   python3 browse.py -where "AGE=50" -classes      for some of the rows
# On the screen (every chapter's screen): N blanks the form; give a few
# cells a value; f keeps just the rows that agree; c brings all back.
import os, sys, glob                # find ../lib and earlier chapters
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{H}/../lib"] + sorted(glob.glob(f"{H}/../ch[0-9]"))
import tui, nb
from collections import Counter
from types import SimpleNamespace as o
from nb import the

# -- model: rows, counted -------------------------------------------------
def model():
  "The csv as a binned table. Nothing is learned."
  t = nb.data()
  return o(t=t, y=t.cols.klass, xs=t.cols.x, rows=t.rows,
           names=[s.rstrip("!") for s in t.raw.cols.names])

def cols(m): return m.xs + [m.y]

def tally(m, rows):
  "[(class, how many of rows, how many of all rows)], most first."
  some, every = (Counter(r[m.y] for r in rs) for rs in (rows, m.rows))
  return sorted(((k, some[k], n) for k, n in every.items()),
                key=lambda z: -z[1])

def spread(m, rows, at):
  "[(range, how many of rows, their commonest class, how many)]."
  out = []
  for v in nb.ranges(m, at):
    ks = Counter(r[m.y] for r in rows if r[at] == v)
    k, n = ks.most_common(1)[0] if ks else ("", 0)
    out += [(v, sum(ks.values()), k, n)]
  return out

# -- screen: this chapter's bits. The filter (f, c) is tui's: these just
# count tui.rows(ui), the rows it keeps -----------------------------------
pct, bar = tui.pct, tui.bar

def now(ui):
  "Once per redraw: the rows the filter keeps, and their class counts."
  rows = tui.rows(ui); return o(best="", rows=rows,
                                kls=tally(ui.m, rows))

def info(ui, d):
  n, n0 = len(d.rows), len(ui.m.rows)
  k, a, _ = d.kls[0]; k0, _, a0 = max(d.kls, key=lambda z: z[2])
  return [(f"data: {os.path.basename(the.file)}", tui.CYAN),
          (f"selected {n} of {n0} rows", 0),
          (f"mostly {k}: {pct(a, n)}", tui.GREEN),
          (f"all rows, mostly {k0}: {pct(a0, n0)}", 0)]

def classes(ui, d):
  "Each class: its selected rows, its share of them, and of all rows."
  n, n0 = len(d.rows), len(ui.m.rows)
  return [(f"{'class':16}{'rows':>6}{'share':>7}{'(all)':>7}",
           tui.CYAN)] + [
    (f"{str(k)[:15]:16}{a:6}{pct(a, n):>7}{pct(b, n0):>7}  {bar(a, n)}",
     0 if j else tui.GREEN) for j, (k, a, b) in enumerate(d.kls)]

def column(ui, d):
  "The column at the cursor: each range's selected rows, and their class."
  m, at = ui.m, tui.here(ui); all = spread(m, d.rows, at)
  top = max(a for _, a, *_ in all)
  out = [(f"{m.names[at]}: the selected rows in each range", tui.CYAN)]
  for v, a, k, b in all:
    on = v == ui.row[at]
    out += [(f"{' >'[on]}{nb.span(m, at, v):>14}{a:5} {bar(a, top, 6):6} "
             f"{pct(b, a) if a else '':>4} {k}", tui.YELLOW if on else 0)]
  return out

def rows(ui, d):
  "The selected rows, from the form's row on: the class, then the rest."
  m = ui.m; ats = [m.y] + m.xs
  line = lambda xs: "".join(f"{str(x)[:10]:>11}" for x in xs)
  return [(line(m.names[at] for at in ats), tui.CYAN)] + [
    (line(nb.span(m, at, r[at]) for at in ats), 0 if j else tui.YELLOW)
    for j, r in enumerate(d.rows[ui.i:ui.i + 40])]

app = tui.App(
  name="browse", the=the, load=model, rows=lambda m: m.rows, cols=cols,
  names=lambda m: m.names, values=nb.ranges, show=nb.span, parse=nb.cell,
  now=now, info=info,
  views=[("classes", classes, "python3 browse.py{where} -classes", tally),
         ("column", column, "python3 browse.py{where} -column", spread),
         ("rows", rows, "python3 browse.py{where} -rows", tui.select)])

# -- the same answers, without the screen ---------------------------------
def eg_classes():
  "each class: its selected rows (-where), and its rows"
  m = model(); rows = tui.chosen(app, m)
  print(f"{len(rows)} of {len(m.rows)} rows")
  for k, a, b in tally(m, rows):
    print(f"  {k:20} {a:5} {pct(a, len(rows)):>4}   of all: {b:5} "
          f"{pct(b, len(m.rows)):>4}")

def eg_column():
  "every column: each range's selected rows, and their commonest class"
  m = model(); rows = tui.chosen(app, m)
  for at in cols(m):
    print(m.names[at])
    for v, a, k, b in spread(m, rows, at):
      print(f"  {nb.span(m, at, v):>16} {a:5}  "
            f"{pct(b, a) if a else '':>4} {k}")

def eg_rows():
  "the first 10 selected rows"
  m = model(); print(*[m.names[at] for at in cols(m)], sep=", ")
  for r in tui.chosen(app, m)[:10]:
    print(*[nb.span(m, at, r[at]) for at in cols(m)], sep=", ")

if __name__ == "__main__": tui.run(app, globals())
