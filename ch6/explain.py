#!/usr/bin/env -S python3 -B
# ch6/explain.py : explain. Why this and not that; the scorecard; what
# to find out next. Wishes: "why that, not the other?", "how does it
# decide in general?", "what should I find out next?"
#   python3 explain.py                the screen: chapter 5's, plus two
#   python3 explain.py -row 0 -why    the same answers, without it
#   python3 explain.py -card
import os, sys, glob                # find ../lib and earlier chapters
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{H}/../lib"] + sorted(glob.glob(f"{H}/../ch[0-9]"))
import tui, nb, doubt
from nb import the

def hue(p): return tui.GREEN if p > 0 else tui.RED if p < 0 else 0

# -- screen: this chapter's bits ------------------------------------------
def note(ui, d, at):
  "Right of each cell: its points for the verdict; or 'ask' if unknown."
  v = ui.row[at]; p = nb.pts(ui.m, d.best, at, v)
  if v != "?": return f"{p:+d}", hue(p)
  return ("ask", tui.YELLOW) if d.asks and d.asks[0][1] == at else ("", 0)

def foot(ui, d):
  return [(f"points for {d.best}:", 0),
          (f"base {d.base:+d} + cells = {d.sum:+d}", 0)]

def why(ui, d):
  "Each cell's push: toward the verdict (+) or the runner-up (-)."
  a, b, votes = nb.whys(ui.m, ui.row, d.best, d.want)
  return [(f"{a} rather than {b}, cell by cell:", tui.CYAN)] + [
    (f"  {p:+4d}  {nb.say(ui.m, at, v)}", hue(p)) for p, at, v in votes]

def card(ui, d, w=20):
  "The column at the cursor, as the card scores it."
  at = tui.here(ui); col, top = nb.column(ui.m, at, d.want)
  out = [(f"{ui.m.names[at]}: points for {d.want}", tui.CYAN)]
  for lo, p in col:
    n = round(w * abs(p) / top)
    bar = f"{'.' * n:>{w}}|" if p < 0 else f"{'':{w}}|{'.' * n}"
    out += [(f"{' >'[ui.row[at] == lo]} {nb.span(ui.m, at, lo):>14}"
             f" {p:+4d} {bar}", hue(p))]
  return out

app = tui.extend(
  doubt.app, name="explain", cols=lambda m: m.ats, note=note, foot=foot,
  views=[("why", why, "python3 explain.py -row {i} -why", nb.whys),
         ("card", card, "python3 explain.py -card", nb.card)])

# -- the same answers, without the screen ---------------------------------
def eg_why():
  "test row -row: each cell's points, the verdict v the runner-up"
  m = nb.model(); a, b, votes = nb.whys(m, m.test[the.row])
  print(f"{a} rather than {b}:")
  for p, at, v in votes: print(f"  {p:+4d}  {nb.say(m, at, v)}")

def eg_card():
  "the scorecard: points per range, for the top columns"
  nb.eg_card()

if __name__ == "__main__": tui.run(app, globals())
