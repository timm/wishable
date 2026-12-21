#!/usr/bin/env python3 -B
# summarize.py : print every number the pamphlet takes from these runs,
# from the saved results in results/ (no rerun needed).
#   cd exp/results && python3 ../summarize.py
import pickle
from statistics import mean, median

def cliffs(x, y):
  n = sum((a > b) - (a < b) for a in x for b in y)
  return abs(n) / len(x) / len(y)

def ks(x, y):
  n, m = len(x), len(y)
  d = max(abs(sum(a <= v for a in x) / n - sum(b <= v for b in y) / m)
          for v in set(x) | set(y))
  return d * (n * m / (n + m)) ** .5

def same(x, y): return cliffs(x, y) <= .195 or ks(x, y) <= 1.36

def load(f):
  return {s: r for s, r in pickle.load(open(f, "rb")).items() if r}

def top(R, K):
  "How many sets each learner is `same` as the best on."
  out = {k: 0 for k in K}
  for r in R.values():
    b = max(K, key=lambda k: mean(r.runs[k]))
    for k in K: out[k] += same(r.runs[k], r.runs[b])
  return out

def table(title, R, K):
  t = top(R, K); print(f"\n{title} ({len(R)} sets)")
  print(f"{'learner':12}{'mean AUC':>9}{'ranked 1st':>11}")
  for k in K:
    print(f"{k:12}{mean(mean(r.runs[k]) for r in R.values()):9.1f}"
          f"{t[k]:11}")

if __name__ == "__main__":
  K = ["nb", "card8", "GaussianNB", "CART", "RF", "LightGBM", "enuf"]
  table("chapter 4: seven learners (runsota.py)", load("allsota.pkl"), K)
  T = load("alltime.pkl")
  print("\nchapter 4: median ms per train+test (runtime.py)")
  for k in K:
    ms = median(1000 * mean(r.secs[k]) for r in T.values())
    print(f"{k:12}{ms:9.1f}")
  print("\nchapter 6: card AUC by columns kept"
        " (runcardk.py, TOP=k)")
  nb = load("allcard.pkl")
  auc = mean(mean(r.runs["nbauc"]) for r in nb.values())
  print(f"{'nb':12}{auc:9.1f}")
  for k, f in [(2, "allcard-top2"), (4, "allcard-top4"), (8, "allcard"),
               (16, "allcard-top16"), ("all", "allcard-top999")]:
    R = load(f + ".pkl")
    print(f"{'card ' + str(k):12}"
          f"{mean(mean(r.runs['cardauc']) for r in R.values()):9.1f}")
  table("chapter 8: bagged cards (runens.py)", load("allens.pkl"),
        ["nb", "card8", "e10L", "e30L", "e100L", "e100P", "RF"])
