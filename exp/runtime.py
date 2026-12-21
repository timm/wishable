# AUC, 5x2, same folds: nb, scorecard (top 8), GaussianNB, CART, RF, LightGBM, enuf
import sys, os, random, pickle, glob, math, warnings
from collections import Counter
from multiprocessing import Pool
sys.path[:0] = [os.path.expanduser("~/gits/txt/guru27s/src/learn"),
                os.path.expanduser("~/gh/enuf-dev")]
import importlib; NB = importlib.import_module("nb"); import enuf
from rdr2cmp import path
from tree import aucs
from types import SimpleNamespace as o
import numpy as np, lightgbm as lgb
from time import perf_counter as now
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
warnings.filterwarnings("ignore")
CAP = 2000
KS = ("nb", "card8", "GaussianNB", "CART", "RF", "LightGBM", "enuf")

def nbScores(kl, kls, row):
  n, nh = sum(len(t.rows) for t in kl.values()), len(kl)
  ls = {k: NB.likes(t, row, n, nh) for k, t in kl.items()}
  m = max(ls.values()); e = {k: math.exp(v - m) for k, v in ls.items()}
  z = sum(e.values()); return [e.get(k, 0) / z for k in kls]

def encode(t, tr, te):
  "One-hot symbols, median-fill numbers, fitted on train only."
  cols = []
  for at in t.cols.x:
    if t.cols.names[at][0].isupper():
      known = sorted(r[at] for r in tr if r[at] != "?"); med = known[len(known) // 2] if known else 0
      cols += [lambda r, at=at, m=med: [m if r[at] == "?" else r[at]]]
    else:
      vals = sorted({str(r[at]) for r in tr})
      cols += [lambda r, at=at, vs=vals: [float(str(r[at]) == v) for v in vs]]
  X = lambda rows: np.array([[x for f in cols for x in f(r)] for r in rows], dtype=float)
  return X(tr), X(te)

def enufVotes(e, rows):
  "enuf.classify, but returning each class's votes (same code, not edited)."
  y = lambda r: r[e.cols.klass]
  z, bins, binned = enuf.capAndBin(e, y, rows, enuf.the.cap, y)
  share = lambda its: {k: n / len(its) for k, n in Counter(k for _, k in its).items()}
  ens = enuf.some(z, binned, 4, share)
  def votes(row):
    v = {}
    for leaf in ens(bins(row)):
      for k, n in leaf.items(): v[k] = v.get(k, 0) + n
    return v
  return votes

def one(s):
  try:
    random.seed(1); NB.the.top = 8; NB.the.file = path(s); t = NB.data(); y = t.cols.klass
    raw = t.raw; e = enuf.data(path(s)); assert len(e.rows) == len(t.rows)
    kls = list(dict.fromkeys(r[y] for r in t.rows)); at = {id(r): i for i, r in enumerate(t.rows)}
    rows = t.rows if len(t.rows) <= CAP else random.sample(t.rows, CAP)
    out = {k: [] for k in KS}; T = {k: [] for k in KS}
    for rep, (tr, te) in enumerate(NB.xval(rows)):
      want = [kls.index(x[y]) for x in te]
      auc = lambda scores: aucs(list(zip(want, scores)))
      t0 = now(); kl = NB.nb(t, tr); sc = [nbScores(kl, kls, x) for x in te]; T["nb"] += [now() - t0]
      out["nb"] += [auc(sc)]
      t0 = now(); kl = NB.nb(t, tr); c = NB.card(kl, NB.tops(t, kl)); sc = [[NB.scores(c, x).get(k, -99) for k in kls] for x in te]; T["card8"] += [now() - t0]
      out["card8"] += [auc(sc)]
      RTR, RTE = [raw.rows[at[id(x)]] for x in tr], [raw.rows[at[id(x)]] for x in te]
      Xtr, Xte = encode(raw, RTR, RTE); ytr = [str(r[y]) for r in RTR]; names = [str(k) for k in kls]
      for name, m in [("GaussianNB", GaussianNB()), ("CART", DecisionTreeClassifier(random_state=rep)),
                      ("RF", RandomForestClassifier(n_estimators=100, random_state=rep, n_jobs=1)),
                      ("LightGBM", lgb.LGBMClassifier(verbose=-1, n_jobs=1, random_state=rep))]:
        try:
          t0 = now(); m.fit(Xtr, ytr); P = m.predict_proba(Xte); T[name] += [now() - t0]
          col = {k: j for j, k in enumerate(m.classes_)}
          out[name] += [auc([[p[col[k]] if k in col else 0 for k in names] for p in P])]
        except Exception as ex: print("fail", s, name, type(ex).__name__, ex, flush=True)
      t0 = now(); random.seed(rep); v = enufVotes(e, [e.rows[at[id(x)]] for x in tr])
      got = [v(e.rows[at[id(x)]]) for x in te]; T["enuf"] += [now() - t0]
      out["enuf"] += [auc([[g.get(k, 0) for k in kls] for g in got])]
    return s, o(nk=len(kls), se="/se/" in path(s), nx=len(t.cols.x), n=len(rows), runs=out, secs=T)
  except Exception as ex:
    print("skip", s, type(ex).__name__, ex, flush=True); return s, None

if __name__ == "__main__":
  W = [s for s, r in pickle.load(open("allcard.pkl", "rb")).items() if r]
  if len(sys.argv) > 1: W = sys.argv[1:]
  print(len(W), "sets", flush=True)
  with Pool(4) as p: R = dict(p.imap_unordered(one, W))
  if len(sys.argv) > 1:
    for s, r in R.items(): print(s, r and {k: round(sum(v) / max(len(v), 1), 1) for k, v in r.runs.items()})
  else: pickle.dump(R, open("alltime.pkl", "wb"))
  print("done", sum(v is not None for v in R.values()))
