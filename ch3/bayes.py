#!/usr/bin/env -S python3 -B
# ch3/bayes.py : the learner itself, naive Bayes.
# Wish: "what is this?" (now with a real model behind the answer)
#   python3 bayes.py                  the screen: chapter 2's, plus "bayes"
#   python3 bayes.py -row 3 -chances  the same answer, without it
import os, sys, glob                # find ../lib and earlier chapters
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{H}/../lib"] + sorted(glob.glob(f"{H}/../ch[0-9]"))
import tui, nb, tables
from nb import the

# -- screen: this chapter's bits ------------------------------------------
def bars(ps, best, w=30):
  "One line per class: a bar as long as its P."
  return [(f"{str(k)[:20]:20} {'█' * (n := round(w * p))}{'░' * (w - n)}"
           f" {p:.2f}", tui.GREEN if k == best else 0) for p, k in ps]

def bayes(ui, d):
  "Naive Bayes' own P for each class, given this row."
  ps = nb.chances(ui.m, ui.row)
  return ([("P(class | this row), naive Bayes:", tui.CYAN)] +
          bars(ps, ps[0][1]) +
          [("", 0), ("each class multiplies its prior by how often it",
                     0), ("has each of this row's values (see likes)", 0)])

app = tui.extend(
  tables.app, name="naive Bayes",
  guess=lambda m, row: nb.classify(m.kl, row),
  views=[("bayes", bayes, "python3 bayes.py -row {i} -chances",
          nb.likes)])

# -- the same answers, without the screen ---------------------------------
def eg_chances():
  "test row -row: naive Bayes' P for each class"
  m = nb.model(); row = m.test[the.row]
  for p, k in nb.chances(m, row): print(f"  {p:.2f}  {k}")
  print(f"really {row[m.y]}")

if __name__ == "__main__": tui.run(app, globals())
