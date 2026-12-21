#!/usr/bin/env -S python3 -B
# ch2/tables.py : tables. Columns that count (Num, Sym), and bins.
# Wish: "what is in this data?"
#   python3 tables.py               the screen: chapter 1's, plus "data"
#   python3 tables.py -data         the same counts, without it
import os, sys, glob                # find ../lib and earlier chapters
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{H}/../lib"] + sorted(glob.glob(f"{H}/../ch[0-9]"))
import tui, nb, major
from collections import Counter
from nb import the

# -- model ----------------------------------------------------------------
def commonest2(tbl):
  "Chapter 1's learner, on a table: its class column already counts."
  s = tbl.cols.all[tbl.cols.klass]; return max(s, key=s.get)

def model():
  "A binned table, split; and chapter 1's label, from the table."
  m = nb.model(); t = nb.Tbl([m.names] + m.train)
  m.label = commonest2(t)
  m.counts = Counter(t.cols.all[t.cols.klass])    # for chapter 1's view
  return m

# -- screen: this chapter's bits ------------------------------------------
def data(ui, d):
  "Each range of the column at the cursor, and its rows per class."
  m, at = ui.m, tui.here(ui); a, ks = nb.about(m), m.klasses
  out = [(f"{a.train} train rows, {a.test} test rows, "
          f"{len(m.xs)} columns", tui.CYAN),
         ("  ".join(f"{k}: {n}" for k, n in a.sizes.items()), 0),
         ("", 0), (f"{m.names[at]:>16} " +
                   "".join(f"{str(k)[:9]:>10}" for k in ks), tui.CYAN)]
  return out + [(f"{nb.span(m, at, lo):>16} " +
                 "".join(f"{n[k]:10}" for k in ks), 0)
                for lo, n in nb.stats(m, at)]

app = tui.extend(
  major.app, name="tables", load=model,
  cols=lambda m: m.xs, values=nb.ranges, show=nb.span, parse=nb.cell,
  views=[("data", data, "python3 tables.py -data", nb.stats)])

# -- the same answers, without the screen ---------------------------------
def eg_data():
  "every column: its ranges, and how many rows of each class have each"
  m = model()
  for at in m.xs:
    print(m.names[at])
    for lo, n in nb.stats(m, at):
      print(f"  {nb.span(m, at, lo):>16}", *(f"{n[k]:6}" for k in n))

if __name__ == "__main__": tui.run(app, globals())
