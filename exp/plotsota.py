# allnb.pkl -> ~/tmp/nb-rules.png, in the layout of enuf-dev's sota-all.png
import pickle, os
from statistics import mean, stdev
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = {s: r for s, r in pickle.load(open("allsota.pkl", "rb")).items() if r and all(len(v) == 10 for v in r.runs.values())}
INK, DIM, GRID = "#191919", "#666666", "#e4e4e2"
INKS = dict(card8=("#257de0", "s"), nb=("#f47230", "o"), GaussianNB=("#b8860b", "v"),
            CART=("#8e8e8e", "x"), RF=("#00a383", "^"), LightGBM=("#c2255c", "D"), enuf=("#7048e8", "P"))
BOLD = ("card8", "nb")
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.edgecolor": DIM,
                     "xtick.color": DIM, "ytick.color": DIM})
def short(s, n=19):
  for x in ("analcatdata_", "-service-center", "-authentication", "-morphological"): s = s.replace(x, "")
  return s[:n]
def tidy(ax):
  ax.grid(axis="y", color=GRID, lw=.7); ax.set_axisbelow(True)
  for k in ("top", "right"): ax.spines[k].set_visible(False)
V = {s: r.runs for s, r in R.items()}
lines = dict(nb="nb.py: naive bayes, all columns", card8="nb.py: scorecard, top 8 columns",
             GaussianNB="GaussianNB", CART="CART", RF="random forest (100)", LightGBM="LightGBM", enuf="enuf")
TAG = dict(nb="nb", card8="card8", GaussianNB="gnb", CART="cart", RF="rf", LightGBM="lgbm", enuf="enuf")
fig = plt.figure(figsize=(16, 13.2))
g = fig.add_gridspec(2, 2, width_ratios=[25, 14.5], hspace=.62, wspace=.06,
                     left=.045, right=.99, top=.815, bottom=.15)
A = [fig.add_subplot(g[0, :]), fig.add_subplot(g[1, 0]), fig.add_subplot(g[1, 1])]
for ax, (lab, a, b) in zip(A, (("2 classes", 2, 2), ("3 to 6 classes", 3, 6),
                                ("7 to 48 classes", 7, 99))):
  x0, X, names = 0, [], []
  for se in (False, True):
    ss = sorted([s for s in R if a <= R[s].nk <= b and R[s].se == se],
                key=lambda s: -mean(V[s]["card8"]))
    if not ss: continue
    if x0: ax.axvline(x0 + .5, color=DIM, lw=1.2, ls=(0, (5, 4))); x0 += 2
    xs = list(range(x0, x0 + len(ss)))
    for h, l in lines.items():
      c, mk = INKS[h]; m = [mean(V[s][h]) for s in ss]
      d = [stdev(V[s][h]) for s in ss]
      big = h in BOLD
      if big: ax.fill_between(xs, [p - q for p, q in zip(m, d)], [min(100, p + q) for p, q in zip(m, d)],
                              color=c, alpha=.12, lw=0)
      ax.plot(xs, m, color=c, lw=2.1 if big else .9, marker=mk, ms=4.6 if big else 3.2,
              mec="white" if mk != "x" else c, mew=.5 if mk != "x" else .8, zorder=3 if big else 2,
              label=None if x0 else l)
    ax.annotate(f"{'SE' if se else 'non-SE'} ({len(ss)})", (x0 - .4, 101.5), fontsize=11,
                fontweight="bold", va="bottom", annotation_clip=False)
    ax.annotate("   ".join(f"{TAG[h]} {mean(mean(V[s][h]) for s in ss):.0f}" for h in lines),
                (x0 - .4, 101.5), xytext=(88, 0), textcoords="offset points", color=DIM,
                va="bottom", annotation_clip=False)
    X += xs; names += [short(s) + (f" ({R[s].nk})" if b > 2 else "") for s in ss]
    x0 = xs[-1] + 1
  ax.axhline(50, color=DIM, lw=1.2, ls=(0, (4, 3)), label="guess (always 50)")
  ax.set_title(f"{lab} ({len(X)} sets{', all non-SE' if b > 2 else ''})", loc="left",
               fontsize=12.5, fontweight="bold", pad=28)
  ax.set_xticks(X, names, rotation=90, fontsize=7.8 if b == 2 else 9)
  ax.set_xlim(-.6, X[-1] + .6); ax.set_ylim(30, 101); tidy(ax)
A[2].set_yticklabels([])
for ax in A[:2]: ax.set_ylabel("AUC on held-out rows (axis starts at 30)", color=DIM)
fig.text(.045, .97, f"AUC: nb.py and its top-8 scorecard v GaussianNB, CART, random forest, LightGBM and enuf, {len(R)} data sets",
         fontsize=15, fontweight="bold")
fig.text(.045, .938, "Mean of 5x2 cross-validation, classes weighted by frequency (bins=7, binned before "
         "the split for nb.py; at most 2000 rows).\n"
         "scikit-learn and LightGBM at default settings, on raw values. Bands (nb.py only): ±1 sd. Sorted by the scorecard's AUC.",
         color=DIM)
h, l = A[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper left", bbox_to_anchor=(.037, .933), ncol=4, frameon=False, fontsize=11)
out = os.path.expanduser("~/tmp/nb-sota-auc.png"); fig.savefig(out, dpi=140, facecolor="white"); print(out)
