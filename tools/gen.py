#!/usr/bin/env -S python3 -B
# gen.py : make everything the pamphlet includes, into var/.
#   var/NAME-screen.tex  the chapter's screen, after some keys
#   var/NAME-model.py    the spread's new model code
#   var/NAME-view.py     the spread's new screen code
#   var/csv.txt          the first rows of data/diabetes.csv
#   var/facts.tex        \fact{NAME-model}: line counts;
#                        \fact{at-FUNCTION}: its file:line
#   python3 tools/gen.py        (run from the repo's root)
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE); OUT = f"{ROOT}/var"
sys.path.insert(0, HERE); import snip

# name: (chapter file, keys pressed, model code, screen code).
# Code is "name" (from lib/nb.py) or "file:name" (from the chapter file).
S = dict(
  ch1=("ch2/major.py", "T",
       "c:load c:commonest c:guess c:right c:model".split(),
       "c:counts c:app".split()),
  ch2=("ch2/tables.py", "2",
       "Num Sym Col welford add Tbl borders bin discretize "
       "c:commonest2".split(), "c:data c:app".split()),
  ch3=("ch3/bayes.py", "3T", "like likes nb classify chances".split(),
       "c:bars c:bayes c:app".split()),
  ch4=("ch4/good.py", "4", "trainTest xval score".split(),
       "c:score c:app".split()),
  ch5=("ch5/doubt.py", "n" * 11 + "5",
       "probs called fit odd trust verdict".split(),
       "c:verdict c:caveat c:trust c:app".split()),
  ch6=("ch6/explain.py", "6", "why whys".split(),
       "c:hue c:note c:foot c:why c:app".split()),
  ch6b=("ch6/explain.py", "7", "points card power tops ask".split(),
        "c:card c:app".split()),
  ch7=("ch7/change.py", "8", "changes flip".split(),
       "c:note c:change c:want c:lock c:apply c:app".split()),
  ch7b=("ch7/change.py", "9", ["plan"], "c:plan c:app".split()),
  ch8=("ch8/near.py", "9V", "place c:gap c:dist c:near c:vote".split(),
       "c:nearby c:app".split()),
  ch8b=("ch8/near.py", "9VV", ["c:kinds"], "c:groups c:app".split()),
  ch9=("ch9/ezql.py", "9VVV",
       "c:q c:versus c:same c:group c:label c:mode c:klass".split(),
       ["c:app"]),
  ch9b=("ch9/ezql.py", "9VVV",
        "c:predict c:describe c:explain c:change c:check c:odd c:ask"
        .split(), "c:answers c:ezql c:app".split()))

TALL = dict(ch9=26, ch9b=26)        # screens that need more than 20 rows

def tui(file, keys, h=20):
  return subprocess.run([sys.executable, "-B", f"{HERE}/shot.py", file,
                         keys, "110", str(h)], cwd=ROOT, text=True,
                        capture_output=True, check=True).stdout

def fact(k, v):
  return f"\\expandafter\\def\\csname fact:{k}\\endcsname{{{v}}}"

def parts(names, chapter):
  "[(file, name)]: 'c:name' is in the chapter file, 'name' in nb.py."
  return [(f"{ROOT}/{chapter}", n[2:]) if n.startswith("c:")
          else (f"{ROOT}/lib/nb.py", n) for n in names]

if __name__ == "__main__":
  os.makedirs(OUT, exist_ok=True); facts = []
  for k, (chapter, keys, model, view) in S.items():
    assert "c:app" in view, f"{k}: every spread must show its app"
    open(f"{OUT}/{k}-screen.tex", "w").write(
      tui(chapter, keys, TALL.get(k, 20)))
    for part, names in (("model", parts(model, chapter)),
                        ("view", parts(view, chapter))):
      chunks = [snip.code(f, [n])[0] for f, n in names]
      open(f"{OUT}/{k}-{part}.py", "w").write(
        "\n\n".join("\n".join(c) for c in chunks) + "\n")
      facts += [fact(f"{k}-{part}", snip.loc(chunks))]
      for f, n in names:
        key = n if f.endswith("nb.py") else f"{k[:3]}-{n}"
        at = snip.where(f)[n][0]
        facts += [fact(f"at-{key}", f"{os.path.basename(f)}:{at}")]
  for f in ["lib/nb.py", "lib/tui.py"] + [c for c, *_ in S.values()]:
    facts += [fact(f"lines-{os.path.basename(f)}",
                   snip.loc([open(f"{ROOT}/{f}").read().splitlines()]))]
  rows = open(f"{ROOT}/data/diabetes.csv").read().splitlines()
  open(f"{OUT}/csv.txt", "w").write(        # a taste of the data file
    "\n".join(rows[:6] + [f"... ({len(rows) - 6} more rows)"]) + "\n")
  facts += [fact("rows-diabetes", len(rows) - 1)]
  open(f"{OUT}/facts.tex", "w").write("\n".join(facts) + "\n")
