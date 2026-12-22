#!/usr/bin/env -S python3 -B
# ch2/major.py : the smallest learner there is: guess the commonest label.
# Two wishes: "what is this?" and "how often is that right?"
#   python3 major.py                  the screen (t tests, T tests all)
#   python3 major.py -row 3 -guess    the same answer, without it
#   python3 major.py -file ../data/car.csv     another data set
import os, sys, glob                # find ../lib and earlier chapters
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{H}/../lib"] + sorted(glob.glob(f"{H}/../ch[0-9]"))
import random, tui
from collections import Counter
from types import SimpleNamespace as o
from nb import csv, the

# -- model ----------------------------------------------------------------
def load(file):
  "The column names, the rows, and which column is the class."
  names, *rows = csv(file)
  return names, rows, [j for j, s in enumerate(names) if s[-1] == "!"][0]

def commonest(rows, y):
  "Learn: the label seen most often. That one word is the whole model."
  return Counter(r[y] for r in rows).most_common(1)[0][0]

def guess(label, row):
  "What is this? Whatever we saw most."
  return label

def right(label, rows, y):
  "How often is that right? The share of rows guessed correctly."
  return sum(guess(label, r) == r[y] for r in rows) / len(rows)

def model():
  "Shuffle; learn from one half; keep the other half to test on."
  names, rows, y = load(the.file)
  random.seed(the.seed); random.shuffle(rows); n = len(rows) // 2
  m = o(names=names, y=y, train=rows[:n], test=rows[n:])
  m.label, m.counts = commonest(m.train, y), Counter(r[y] for r in m.train)
  return m

# -- screen: this chapter's bits ------------------------------------------
def counts(ui, d):
  "The main view: the whole model. Each label, and its train rows."
  m = ui.m; top = max(m.counts.values())
  return [("what it learned, from the train rows:", tui.CYAN)] + [
    (f"  {k:20} {n:5}  {'█' * round(30 * n / top)}",
     tui.GREEN if k == m.label else 0) for k, n in m.counts.most_common()]

app = tui.App(
  name="majority", the=the, load=model,
  mark="to be changed",             # later chapters inherit this
  rows=lambda m: m.test, names=lambda m: m.names,
  cols=lambda m: [at for at in range(len(m.names)) if at != m.y],
  values=lambda m, at: sorted({r[at] for r in m.train}, key=str),
  truth=lambda m, row: row[m.y],
  guess=lambda m, row: guess(m.label, row),
  views=[("model", counts, "python3 major.py -row {i} -guess", guess)])

# -- the same answers, without the screen ---------------------------------
def eg_guess():
  "test row -row: the guess, and how often guessing that is right"
  m = model(); row = m.test[the.row]
  print(f"what is this?  {guess(m.label, row)}  (really {row[m.y]})")
  print(f"how often is that right?  {right(m.label, m.test, m.y):.0%}"
        f" of {len(m.test)} test rows")

if __name__ == "__main__": tui.run(app, globals())
