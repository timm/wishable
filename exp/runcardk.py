# nb v its scorecard (top columns, one v rest points): accuracy, AUC, caveats
import sys, os, random, pickle, glob, math
from multiprocessing import Pool
from statistics import mean
sys.path[:0] = [os.path.expanduser("~/gits/txt/guru27s/src/learn"),
                os.path.expanduser("~/gh/enuf-dev")]
import importlib; NB = importlib.import_module("nb")
from rdr2cmp import path, cells, ROOT, CELLS, OLD
from tree import aucs
from types import SimpleNamespace as o
CAP = 2000
TOP = int(os.environ.get("TOP", 8)); NB.the.top = TOP
def nbScores(kl, kls, row):
  n, nh = sum(len(t.rows) for t in kl.values()), len(kl)
  ls = {k: NB.likes(t, row, n, nh) for k, t in kl.items()}
  m = max(ls.values()); e = {k: math.exp(v - m) for k, v in ls.items()}
  z = sum(e.values()); return [e.get(k, 0) / z for k in kls]
def one(s):
  try:
    NB.the.top = TOP; NB.the.file = path(s); t = NB.data(); y = t.cols.klass
    kls = list(dict.fromkeys(r[y] for r in t.rows))
    rows = t.rows if len(t.rows) <= CAP else random.sample(t.rows, CAP)
    out = {k: [] for k in ("nb", "card", "nbauc", "cardauc", "most", "bad")}
    for tr, te in NB.xval(rows):
      kl = NB.nb(t, tr); c = NB.card(kl, NB.tops(t, kl))
      most = max(kl, key=lambda k: len(kl[k].rows))
      out["nb"] += [100 * mean(NB.classify(kl, x) == x[y] for x in te)]
      out["card"] += [100 * mean(NB.carded(c, x) == x[y] for x in te)]
      out["nbauc"] += [aucs([(kls.index(x[y]), nbScores(kl, kls, x)) for x in te])]
      out["cardauc"] += [aucs([(kls.index(x[y]), [NB.scores(c, x).get(k, -99) for k in kls]) for x in te])]
      out["most"] += [100 * mean(x[y] == most for x in te)]
    return s, o(nk=len(kls), se="/se/" in path(s), nx=len(t.cols.x), runs=out)
  except Exception as e:
    print("skip", s, type(e).__name__, e, flush=True); return s, None
if __name__ == "__main__":
  W = {os.path.basename(f)[:-4] for f in glob.glob(f"{ROOT}*.csv", recursive=True)}
  W = {s: cells(s) for s in W}; W = [s for s, n in W.items() if n <= CELLS or s in OLD]
  if os.environ.get("BIG"):
    old = pickle.load(open("allcard.pkl", "rb")); W = [s for s in W if old[s] and old[s].nk > 6]
  old = pickle.load(open("allcard.pkl", "rb")); W = [s for s in W if s in old]
  W.sort(key=lambda s: -cells(s)); print(len(W), "sets", flush=True)
  with Pool(8) as p: R = dict(p.imap_unordered(one, W))
  pickle.dump(R, open(f"card-top{TOP}.pkl" if os.environ.get("BIG") else f"allcard-top{TOP}.pkl", "wb")); print("done", sum(v is not None for v in R.values()))
