#!/usr/bin/env -S python3 -B
# ch5/doubt.py : doubt. How sure, is this row strange, should I trust it.
# From here on, the verdict is the scorecard's (see chapter 6).
# Wish: "should I trust this verdict?"
#   python3 doubt.py                  the screen: chapter 4's, plus "trust"
#   python3 doubt.py -row 11 -trust   the same answer, without it
import os, sys, glob                # find ../lib and earlier chapters
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{H}/../lib"] + sorted(glob.glob(f"{H}/../ch[0-9]"))
import tui, nb, good
from nb import the

DOUBT = dict(strange="this row is unlike the rows learned from",
             close="the top two classes are nearly tied")

# -- screen: this chapter's bits ------------------------------------------
def verdict(ui, d, w=30):
  "The info pane: P per class, then the truth, and any doubts."
  why = {reason for reason, _ in d.doubts}
  real = "unknown" if d.real == "?" else d.real
  return [(f"{str(k)[:20]:20} {'█' * (n := round(w * p))}{'░' * (w - n)}"
           f" {p:.2f}" + (" < want" if k == d.want else ""),
           tui.GREEN if k == d.best else 0) for p, k in d.ps[:6]] + [
          (f"really {real}; fits better than {100 * d.odd:.0f}% of rows",
           0)] + [("doubts:" + " STRANGE ROW" * ("strange" in why) +
                   " TOO CLOSE TO CALL" * ("close" in why) +
                   " CAVEAT" * ("caveat" in why), tui.RED)] * bool(why)

def caveat(m, c, ink):
  return [(f"  {c.kl}: card says {c.says:.2f}, rows say {c.data:.2f}"
           f" (n={c.n})", ink),
          ("      " + " and ".join(nb.say(m, *x) for x in c.ranges), ink)]

def trust(ui, d):
  "The reasons to doubt this verdict; then every caveat."
  m, mine = ui.m, [x for reason, x in d.doubts if reason == "caveat"]
  out = [(f"{len(d.doubts)} reasons to doubt this verdict:"
          if d.doubts else "no reason found to doubt this verdict",
          tui.CYAN)]
  for reason, x in d.doubts:
    out += (caveat(m, x, tui.RED) if reason == "caveat" else
            [(f"  {DOUBT[reason]} ({x:.2f})", tui.RED)])
  out += [("", 0), (f"all {len(m.bad)} caveats (card v rows differ):",
                    tui.CYAN)]
  for c in m.bad:
    if c not in mine: out += caveat(m, c, 0)
  return out

app = tui.extend(
  good.app, name="doubt",
  now=lambda ui: nb.verdict(ui.m, ui.row, getattr(ui, "want", None)),
  guess=nb.called, info=verdict,
  views=[("trust", trust, "python3 doubt.py -row {i} -trust",
          nb.trust)])

# -- the same answers, without the screen ---------------------------------
def eg_trust():
  "test row -row: its verdict, and the reasons to doubt it"
  m = nb.model(); d = nb.verdict(m, m.test[the.row])
  print(f"row {the.row}: {d.best} (really {d.real});"
        f" {len(d.doubts)} doubts")
  for reason, x in d.doubts:
    print(f"  {reason}", DOUBT.get(reason, x.kl if reason == "caveat"
                                   else x))

if __name__ == "__main__": tui.run(app, globals())
