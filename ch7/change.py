#!/usr/bin/env -S python3 -B
# ch7/change.py : change. What would flip this row; what should the
# group change. Wishes: "what would change the verdict?", "what should
# the group change?"
#   python3 change.py                the screen: chapter 6's, plus two
#   python3 change.py -row 0 -flip   the same answers, without it
#   python3 change.py -plan
import os, sys, glob                # find ../lib and earlier chapters
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{H}/../lib"] + sorted(glob.glob(f"{H}/../ch[0-9]"))
import tui, nb, explain
from nb import the

def locked(ui): return ui.__dict__.setdefault("locked", set())

# -- screen: this chapter's bits ------------------------------------------
def note(ui, d, at):
  "Chapter 6's note, with an x on columns we may not change."
  s, c = explain.note(ui, d, at)
  return ("x " if at in locked(ui) else "") + s, c

def change(ui, d):
  "The fewest changes that make this row the class we want."
  if d.want == d.best: return [(f"already {d.want} (c picks a class)", 0)]
  f = nb.flip(ui.m, ui.row, d.want, locked(ui))
  out = [(f"to become {d.want}:", tui.CYAN)] + [
    (f"  {g:+4d}  {nb.say(ui.m, at, old)}  ->  {nb.span(ui.m, at, new)}",
     tui.GREEN) for g, at, old, new in f.moves]
  out += [("", 0), ("that flips it (a applies it)" if f.ok else
                    "even so, it does not flip", 0 if f.ok else tui.RED),
          (f"{f.seen} rows already have these values", tui.RED * f.few)]
  return out + [("caveat: the card is off here (see trust)", tui.RED)
                ] * bool(f.bad)

def plan(ui, d):
  "Over all rows of this class: the changes that flip the most."
  key = (d.best, d.want, frozenset(locked(ui)))
  plans = ui.__dict__.setdefault("plans", {})
  if key not in plans:               # slow, so remember each answer
    plans[key] = nb.plan(ui.m, d.best, d.want, locked(ui))
  p = plans[key]
  return [(f"{p.have} to {d.want}:", tui.CYAN),
          (f"{p.flipped} of {p.rows} rows can flip. The changes they use:",
           0)] + [(f"  {k:5} rows  {nb.say(ui.m, at, new)}", 0)
                  for (at, new), k in p.moves]

def want(ui, k):
  ks = ui.m.klasses; d = tui.now(ui)
  ui.want = ks[(ks.index(d.want) + 1) % len(ks)]
def lock(ui, k): locked(ui).symmetric_difference_update({tui.here(ui)})
def apply(ui, k):
  ui.row = nb.flip(ui.m, ui.row, tui.now(ui).want, locked(ui)).row

app = tui.extend(
  explain.app, name="change", note=note,
  views=[("change", change, "python3 change.py -row {i} -flip", nb.flip),
         ("plan", plan, "python3 change.py -plan", nb.plan)],
  keys=[("c", "want", tui.K("c"), want), ("x", "lock", tui.K("x"), lock),
        ("a", "apply", tui.K("a"), apply)])

# -- the same answers, without the screen ---------------------------------
def eg_flip():
  "test row -row: the fewest changes that would make it class -want"
  m = nb.model(); r = m.test[the.row]; d = nb.verdict(m, r, the.want)
  f = nb.flip(m, r, d.want)
  print(f"row {the.row} to {d.want}: "
        f"{'flips' if f.ok else 'does not flip'} ({f.seen} rows agree)")
  for g, at, old, new in f.moves:
    print(f"  {g:+4}  {nb.say(m, at, old)}  ->  {nb.span(m, at, new)}")

def eg_plan():
  "over the rows of test row -row's class: what most often flips them"
  nb.eg_plan()

if __name__ == "__main__": tui.run(app, globals())
