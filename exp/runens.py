# ensembles of scorecards, enuf-style: n cards, each on half the train rows
# and sqrt(|x|) random columns; votes summed as P (enuf) or as log odds.
# Same sets and folds as runsota.py, so results pair with allsota.pkl.
import sys, os, random, pickle, math
from multiprocessing import Pool
sys.path[:0] = [os.path.expanduser("~/gits/txt/guru27s/src/learn"),
                os.path.expanduser("~/gh/enuf-dev")]
import importlib; NB = importlib.import_module("nb")
from rdr2cmp import path
from tree import aucs
from types import SimpleNamespace as o
import numpy as np, warnings
from sklearn.ensemble import RandomForestClassifier
warnings.filterwarnings('ignore')
from runsota import encode
CAP, NS = 2000, (10, 30, 100)
sig = lambda z: 1 / (1 + math.exp(-max(-50, min(50, z))))

def nbScores(kl, kls, row):
  n, nh = sum(len(t.rows) for t in kl.values()), len(kl)
  ls = {k: NB.likes(t, row, n, nh) for k, t in kl.items()}
  m = max(ls.values()); e = {k: math.exp(v - m) for k, v in ls.items()}
  z = sum(e.values()); return [e.get(k, 0) / z for k in kls]

def cards(t, tr, n, rnd):
  k = math.ceil(math.sqrt(len(t.cols.x))); out = []
  for _ in range(n):
    half = rnd.sample(tr, max(1, len(tr) // 2))
    out += [NB.card(NB.nb(t, half), rnd.sample(t.cols.x, min(k, len(t.cols.x))))]
  return out

def one(s):
  try:
    random.seed(1); NB.the.top = 8; NB.the.file = path(s); t = NB.data(); y = t.cols.klass
    kls = list(dict.fromkeys(r[y] for r in t.rows))
    rows = t.rows if len(t.rows) <= CAP else random.sample(t.rows, CAP)
    raw = t.raw; at = {id(r): i for i, r in enumerate(t.rows)}
    out = {k: [] for k in ["nb", "card8", "RF"] + [f"e{n}{v}" for n in NS for v in "PL"]}
    for rep, (tr, te) in enumerate(NB.xval(rows)):
      want = [kls.index(x[y]) for x in te]; auc = lambda sc: aucs(list(zip(want, sc)))
      kl = NB.nb(t, tr); c = NB.card(kl, NB.tops(t, kl))
      out["nb"] += [auc([nbScores(kl, kls, x) for x in te])]
      out["card8"] += [auc([[NB.scores(c, x).get(k, -99) for k in kls] for x in te])]
      RTR, RTE = [raw.rows[at[id(x)]] for x in tr], [raw.rows[at[id(x)]] for x in te]
      Xtr, Xte = encode(raw, RTR, RTE); names = [str(k) for k in kls]
      m = RandomForestClassifier(n_estimators=100, random_state=rep, n_jobs=1).fit(Xtr, [str(r[y]) for r in RTR])
      col = {k: j for j, k in enumerate(m.classes_)}
      out["RF"] += [auc([[p[col[k]] if k in col else 0 for k in names] for p in m.predict_proba(Xte)])]
      rnd = random.Random(100 + rep); cs = cards(t, tr, max(NS), rnd)
      S = [[NB.scores(c, x) for c in cs] for x in te]      # per row, per card
      for n in NS:
        out[f"e{n}P"] += [auc([[sum(sig(s.get(k, -50)) for s in ss[:n]) for k in kls] for ss in S])]
        out[f"e{n}L"] += [auc([[sum(s.get(k, -50) for s in ss[:n]) for k in kls] for ss in S])]
    return s, o(nk=len(kls), se="/se/" in path(s), runs=out)
  except Exception as e:
    print("skip", s, type(e).__name__, e, flush=True); return s, None

if __name__ == "__main__":
  W = sorted((s for s, r in pickle.load(open("allsota.pkl", "rb")).items() if r),
             key=lambda s: -len(open(path(s)).readlines()))
  if len(sys.argv) > 1: W = sys.argv[1:]
  with Pool(8) as p: R = dict(p.imap_unordered(one, W))
  if len(sys.argv) > 1:
    for s, r in R.items(): print(s, r and {k: round(sum(v) / len(v), 1) for k, v in r.runs.items()})
  else: pickle.dump(R, open("allens.pkl", "wb"))
  print("done", sum(v is not None for v in R.values()))
