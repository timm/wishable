#!/usr/bin/env -S python3 -B
# ch4/good.py : is it any good? Held-out rows, a baseline, a table of
# mistakes. Wish: "is it better than guessing?"
#   python3 good.py               the screen: chapter 3's, plus "score"
#   python3 good.py -score        the same answer, without it
import os, sys, glob                # find ../lib and earlier chapters
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{H}/../lib"] + sorted(glob.glob(f"{H}/../ch[0-9]"))
import tui, nb, bayes
from nb import the

# -- screen: this chapter's bits ------------------------------------------
def score(ui, d):
  "Test rows: right v the majority guess; then which labels get mixed."
  m = ui.m; s = nb.score(m, lambda r: ui.app.guess(m, r)); ks = m.klasses
  return [(f"on {len(m.test)} test rows:", tui.CYAN),
          (f"  this model     {s.acc:6.0%}", tui.GREEN),
          (f"  always {str(s.most)[:9]:9}{s.base:6.0%}", 0), ("", 0),
          ("really (down) v guessed (across):", tui.CYAN),
          (f"{'':16}" + "".join(f"{str(k)[:9]:>10}" for k in ks), 0)] + [
          (f"{str(r)[:15]:16}" + "".join(f"{s.table[r, g]:10}"
                                         for g in ks), 0) for r in ks]

app = tui.extend(bayes.app, name="is it good?",
                 views=[("score", score, "python3 good.py -score",
                         nb.score)])

# -- the same answers, without the screen ---------------------------------
def eg_score():
  "test rows: how often naive Bayes is right, v the majority guess"
  m = nb.model(); s = nb.score(m, lambda r: nb.classify(m.kl, r))
  print(f"naive Bayes {s.acc:.0%}, always {s.most} {s.base:.0%}")

if __name__ == "__main__": tui.run(app, globals())
