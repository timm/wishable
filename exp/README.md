# Experiments behind the pamphlet's numbers

Chapters 4, 6 and 8 quote results over 137 classification data sets.
`results/` holds the saved runs; `summarize.py` prints every quoted
number from them:

    cd exp/results && python3 ../summarize.py

To rerun (each takes 5 to 20 minutes on 8 cores):

| script | writes | chapter |
|---|---|---|
| `runsota.py` | `allsota.pkl`: AUC, 7 learners, 5x2 | 4 |
| `runtime.py` | `alltime.pkl`: the same, timed | 4 |
| `TOP=k runcardk.py` | `allcard-topk.pkl`: card with k columns | 6 |
| `runens.py` | `allens.pkl`: bagged cards | 8 |
| `plotsota.py` | `~/tmp/nb-sota-auc.png` | 4 |

Run them from `results/` (they read and write pickles there).
`runsota.py`, `runtime.py` and `runcardk.py` take their list of sets
from `allcard.pkl`. They need:

- `~/gits/txt/guru27s/src/learn` (nb.py) and `~/gh/enuf-dev`
  (enuf.py, rdr2cmp.py for data paths, tree.py for AUC);
- data in `~/gits/moot/classify`;
- `scikit-learn`, `lightgbm`, `numpy` (and `matplotlib` to plot).

Caveats: `allcard.pkl` was first made by an earlier script, not kept;
`runcardk.py` with `TOP=8` remakes it. `runsota.py` and `runtime.py`
were separate runs, so their AUCs differ slightly. Timings come from one
laptop with 4 jobs at once. The trust result in chapter 5 (77% vs 64%)
is one split of diabetes.csv, from `nb.py` alone.
