#!/usr/bin/env -S python3 -B
# gen.py : for one enuf module, write what its chapter includes, to var/:
#   NAME-test_x.py    the source of each test_x (and of pilot/myNAME.py's)
#   NAME-test_x.out   what "python3 -m enuf.NAME -x" printed
#   NAME-fn.py        the source of every other function, by name
#   NAME-src.py, NAME-my.py   the whole files, for numbered listings
#   NAME-lines.tex    the line number of every name (and of MARKS)
#   NAME-loc.tex      how many lines of code the module has
#   NAME-wrongN.out   a test's output after one planted bug (see WRONG)
# So the chapter never pastes code or output: rerun this and it is current.
#   python3 pilot/gen.py lib
import importlib, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{HERE}/../tools"]
import snip

def run(cmd):
  p = subprocess.run(cmd, capture_output=True, text=True)
  out = (p.stdout + p.stderr).rstrip()
  return out or "(no output: every assert passed)"

# Question 2's seed: break one line, keep what the test then prints.
WRONG = dict(lib=[("csv", "for f in [int, float]:", "for f in [float, int]:")])

def wrong(src, test, old, new):
  "Run -test on a copy of src with old swapped for new: a planted bug."
  code = open(src).read(); assert old in code, old
  with tempfile.TemporaryDirectory() as d:
    open(f"{d}/m.py", "w").write(code.replace(old, new))
    p = subprocess.run([sys.executable, "-B", f"{d}/m.py", "-" + test],
                       capture_output=True, text=True)
  return (p.stdout + p.stderr.strip().split("\n")[-1]).rstrip()

# Lines worth a pointer that are not the start of a def: name -> some
# text found on that line. (Every top-level name gets a pointer anyway.)
MARKS = dict(lib=dict(
  shebang="#!/usr/bin/env", walrus="if line := line.strip()",
  pick="lo, hi = (mid + 1, hi)", ordefault='or ["-h"]', isbool="is bool",
  none="if x is None", star="print(*[", pad="{name:9}",
  copy="xs = xs[:]", lstrip='.lstrip("-")', fork='get_context("fork")',
  eafp="try: return f(s)", findall="re.findall", doc="f.__doc__",
  globals="globals())", egs="egs = {k[5:]", setattr="setattr(the, k, coerce",
  seed="random.seed(seed)", imap="imap_unordered", quartiles="q{p}",
  yields="yield [coerce(x)", order="for f in [int, float]"))

def lines(tag, file, marks={}):
  "TeX: \\csname ln:tag:name\\endcsname = the line where name starts."
  at = {k: v[0] for k, v in snip.where(file).items()}
  src = open(file).read().splitlines()
  for k, text in marks.items():
    at[k] = next(n for n, s in enumerate(src, 1) if text in s)
  return "\n".join(f"\\expandafter\\def\\csname ln:{tag}:{k}"
                   f"\\endcsname{{{n}}}" for k, n in at.items())

def main(name):
  var = f"{HERE}/../var"; os.makedirs(var, exist_ok=True)
  put = lambda f, s: open(f"{var}/{name}-{f}", "w").write(s + "\n")
  src = importlib.import_module(f"enuf.{name}").__file__
  mine = f"{HERE}/my{name}.py"
  loc = sum(1 for s in open(src) if s.strip() and s.strip()[0] != "#")
  open(f"{var}/{name}-loc.tex", "w").write(f"{loc} %\n")
  code = open(src).read().rstrip()
  put("last.tex", f"{len(code.splitlines())} %")
  put("src.py", code.split("\n# -- Tests")[0].rstrip())    # listed: all
                                                # but the tests
  ls = lines(name, src, MARKS.get(name, {}))
  if os.path.exists(mine):
    put("my.py", open(mine).read().rstrip()); ls += "\n" + lines("my", mine)
  put("lines.tex", ls)
  for n, (test, old, new) in enumerate(WRONG.get(name, []), 1):
    put(f"wrong{n}.out", wrong(src, test, old, new))
  for file, cmd in [(src, [sys.executable, "-B", "-m", f"enuf.{name}"]),
                    (mine, [sys.executable, "-B", mine])]:
    if not os.path.exists(file): continue
    for fn in snip.where(file):
      put(f"{fn}.py", "\n".join(snip.code(file, [fn])[0]))
      if fn.startswith("test_"): put(f"{fn}.out", run(cmd + ["-" + fn[5:]]))

if __name__ == "__main__": main(*sys.argv[1:])
