# wishable recipe: a prompt for turning one small learner into a pamphlet

Give this file, plus one learner `x.py`, to an LLM or a person. The result is a
short pamphlet, a chain of tiny TUIs, and exercises that pull students into the code.
First worked case: `nb.py` in github.com/txt/guru27s/src/learn.

Pamphlet title: "Wishes That Work". Subtitle: "How to be an AI engineer".
`wishable` is the name of the method and the repo, not the title.
Name checks: `wishable` is free on PyPI and has no Urban Dictionary entry
(Dec 2026). Not yet checked: prior use in the literature.
Licence: not yet decided. Leaning MIT for code (matches the author's other
repos); the pamphlet text needs its own licence, e.g. CC BY 4.0.

## Purpose

- A UI is a tool for discovering actions. Here, actions are functions with a CLI.
- The TUIs are a trick. Their job is to make students browse the code and propose
  changes to it.
- Claim under test: if the code is factored into small reusable parts, each new
  wish costs less new code than the one before.

## Background: many ways to divide the space of wishes

There is no canonical list of wishes, and no best one. Every list below is a
sample of the same process: map a sentence in customer words onto a small set of
operations. Lists grow without end; the operators should level off. Keep three
things apart: the ask (goal G), the operators (theory T), and the criteria that
rank answers (BEST).

### The process (wishable)

    wishable(wish, T):
      G      = restate the wish; the customer confirms it
      worlds = [A for A in propose(G, T)        # LLM proposes
                  if proves(T, A, G)            # symbolic check
                  and consistent(T, A)]         # symbolic check
      return best(worlds) or "can't"            # "can't" is a valid answer

Return the assumptions A with the answer. Log every "can't": that log says which
operator to add next.

### Want versus can

| | Want | Can |
|---|---|---|
| Idea | abduction: assumptions that reach the goal, no contradiction | clusters of rows that reach the goal |
| Role | specification | implementation |
| Question | what is possible? | what has happened? |

Abduction, as data: T = the table; a consistent world = a cluster (rows seen
together); A = the ranges that select it; contradiction = an empty cluster;
BEST = sort clusters by goal score, size, and number of ranges.
Gaps this leaves: (1) valid but never seen; (2) seen but forbidden by a rule not
in the data, so keep a short list of hard rules as a filter; (3) non-tabular
data; (4) a misread wish.

### The lists (all are samples; use them as sources of wishes)

| List | Items | Use in the pamphlet |
|---|---|---|
| Menzies 1996, abduction | prediction, classification, explanation, tutoring, qualitative reasoning, planning, monitoring, set-covering diagnosis, consistency-based diagnosis, validation, verification | ch 8: the "want" |
| Pearl's ladder | see (association), do (intervention), imagine (counterfactual) | orders ch 5, 6, 7 |
| Explanation triggers (Rayegan and Menzies, Table 9) | how do I use it; how does it work; what did it just do; what does it achieve; what will it do next; how much effort; what if it gets it wrong; how to avoid failure modes; what if x were different; why not z | customer sentences for panels |
| 17 criteria for a good explanation | formal, testable, understandable, frugal, robust, failure-aware, fast, modular, exploits capacities, satisficing, predictable, actionable, local, effort estimate, counterfactual, contrastive, error recovery | these are BEST, not wishes |
| Buse and Zimmermann, 3 by 3 | trends, alerts, forecasting; summarization, overlays, goals; modeling, benchmarking, simulation | ch 8 list |
| Algebra under that grid | group, sort, select, contrast, describe; Tree = recursive contrast | candidate operators |
| Four verbs | keep, fold, sort, label (label is the only one that costs) | candidate operators |
| Ten skills (seai26f project) | remember, guess, certify, flow, blame, justify, choose, fix, spot, race | chapter exercises |
| SHORT queries | reachable goals; key decisions; shadow set; monitors; hardening; distinct products; migration paths | ch 8 list; need a theory, not a table |
| Abduction for business | solve T and A gives G for a different unknown: plan, root cause, cheapest way, conflicts, robust choice, positioning, what changed | ch 8 list |
| EZQL | SELECT .. SORT BY distx .. FIRST k; SOME n OF (..); EXPLAIN a VERSUS b | one way to write the operators |

Not yet understood, so not required for the first build: the EZQL grammar; the
20 business questions from the EZQL study; the definitions behind the 17
criteria; BEST per task in the 1996 paper. The pamphlet must work without them.
Add each one only when it can be explained in a paragraph.

Caution on Pearl: clusters give contrastive answers (nearest different outcome,
smallest change), not true rung 3. Say "contrastive", not "causal".

### What overlaps

Most wishes in these lists reduce to about six operators: nearest (guess, spot),
group (remember), explain-versus (blame, justify, fix: one operator, three
arguments), label (choose), same (certify, race), on-arrival (flow). This is a
conjecture. Test it: freeze the operators, feed in unseen wishes, and plot
operators against wishes.

### Tabular first, then the rest

Tabular data: the services work directly. Other data (text, images, series):
featurize to a table, then attribute conclusions back to the raw input. One
adapter with three hooks: mutate(x), featurize(x), score(row). Only mutate
changes with the data type. Attribution cost is model calls, so choosing the
next mutation under a budget is active learning.

### Norman

Gulf of execution = wishable (which actions get my wish?). Gulf of evaluation =
why, trust, odd (was that what I wanted?). Every panel shows what you can do
here, what just happened, and how to do it without the screen.

## Inputs

- `x.py`: one learner, plain functions, no dependencies beyond the standard library.
- One or more csv files (row 1 names the columns).
- A list of wishes in customer words, e.g. "why that, and not the other?".

## Outputs

| File | Role |
|---|---|
| `wishable.tex` | the pamphlet. Landscape, two columns. |
| `x.py` | the model. One file. Section banners numbered by chapter. |
| `tui0.py` | all screen machinery. Students do not open it. |
| `tuiN.py` | one per chapter N. Imports the one before. Adds panel rows. |
| `Makefile` | builds the pdf, runs every demo, runs the checks below. |

## Rules

1. Model and view are separate. `x.py` returns data and never prints from a
   service. A view does no arithmetic. Both are checked by grep in the Makefile.
2. A panel is one row: (key, customer sentence, service function, draw, on-event).
   `draw(state)` yields lines; a line is a list of (style, text) pairs.
3. `tuiN.py` is `tui(N-1)` plus rows. Keep each addition as short as possible:
   ideally less than a few dozen lines, and better if shorter. For scale, the
   panels in the current `nbtui.py` take 4 to 10 lines each. A new gesture (a
   new thing the user can do to the row, such as lock a column) costs more;
   put it in `tui0.py` so later chapters reuse it. Report the real counts.
4. The status line always shows two things for the current panel: the CLI command
   that gives the same answer, and `file:line` of the service function.
5. Code browsing belongs to the editor, not the TUI. The TUI only points.
6. The TUI must have arrow keys, mouse, colour and live redraw. Use curses
   (Windows: `pip install windows-curses`). Only `tui0.py` may import curses.
7. The same `draw` output feeds three back ends: curses (live), ANSI (CLI), and
   LaTeX (pamphlet). Screens in the pamphlet are text, made by `make`, never images.
8. Never paste code into the .tex. Include it from the files by tag or line range.
9. Teach each tool in the chapter that first needs it. No theory chapter up front.
10. Every chapter is one 45 minute session and ends with a feel-good exercise:
    find (click file:line), change one thing, see the screen change. 5 minutes.
11. Each spread prints the count of new lines of code for that wish.

## Chapters

| # | Chapter | Exercise |
|---|---|---|
| 0 | wishable: the three opening paragraphs | |
| 1 | one tiny learner (majority class), two tiny wishes | run it |
| 2 | tables: Num, Sym, Tbl, bins, missing values | summarize a csv |
| 3 | the learner itself; first TUI; Norman's two gulfs | classify by hand |
| 4 | is it any good? splits, seeds, metrics, `same`, baselines | beat majority |
| 5 | doubt: how sure, is this strange, should I trust it | find a doubtful row |
| 6 | explain: why this, how in general, what to ask next | add one panel |
| 7 | change: what would flip it, what should the group do | lock a column |
| 8 | new wishes: one worked in full (model repair), then a list | pick one |
| 9 | beyond tables: featurize, then attribute back to the raw input | words to table |

Chapter 8 opens with "want versus can": abduction says what a right answer is;
clusters of seen rows are how we get one cheaply; the gap is the list.

## Each spread

- Top left: the wish in customer words, its formal name, the exercise.
- Top right: the TUI screen (text, coloured).
- Bottom, full width: the new code (listings, up to 75 characters wide).
- Chapter end: the exercise, then "Read next": two or three keys, one line each
  on why to read it. All entries live in one bibliography at the back.

## Baselines (chapter 4 onward)

Each family of wishes has its own baseline and its own score. Classify: majority,
OneR, logistic regression, LightGBM, TabICLv2. How sure: Platt, isotonic; Brier.
Strange: Isolation Forest, LOF. Trust: top-probability threshold, conformal.
Why: LIME, SHAP, Anchors. Flip: DiCE, actionable recourse. Repair: retrain from
scratch, and ripple-down rules (Compton and Jansen): on a wrong conclusion, add
an exception rule at the point of failure, keep the case as its cornerstone, and
check that no earlier cornerstone case changes. Score repair as rows fixed
against rows broken. Compare with `same`; report a difference only when `same`
finds one.

## Checks before you say "done"

- `make` builds the pdf and every demo runs.
- Each `tuiN.py` runs alone and shows every panel from earlier chapters.
- Every command on a status line, pasted into a shell, gives the panel's answer.
- New lines per wish are reported, and they fall. If they do not fall, say so.
- A reader can do each exercise in 5 minutes without help.

## Chapter 0 text (use as written)

    AI is a genie: say a wish, and it tries to make that wish come true. But
    anyone who has read the old stories knows that wishes go wrong. The genie
    gives you what you said, not what you meant.

    Engineers know what to watch when working with wishes. Which wish is
    which? What wishes will work? Why won't the weak ones work? What would
    we wager on the winner? And when a wish goes wrong, what went wrong, and
    what is the way to win it back?

    Wise wizards also rework their wands. When a wish works only weakly, we
    do not whisper it again and hope. We rewrite the workings underneath:
    split the spell into smaller ones, and reuse them. Then what once worked
    weakly, for one wish, now wins widely, for whatever wonders we will want.

Each question maps to a part: which wish is which = restate and confirm; what
will work = coverage; why not = "can't" with a reason; wager = trust; what went
wrong = diagnosis; win it back = repair; rework the wand = refactor for reuse.

## What nb.py already grants (sentence, formal name, function)

| Customer sentence | Formal name | Function |
|---|---|---|
| What is this? | classification | `classify`, `carded` |
| How sure are you? | calibration | `probs` |
| Why that, not the other? | contrastive explanation | `why` |
| How does it decide in general? | global explanation | `card`, `show` |
| What should I find out next? | missing knowledge | `ask` |
| Is this one strange? | anomaly detection | `odd` |
| Should I trust this verdict? | abstention | `trust`, `caveats` |
| What would change the verdict? | counterfactual | `changes`, `flip` |
| What should the group change? | planning | `plan` |
| Where does adding points mislead? | independence audit | `audit` |
| Is it better than guessing? | baselining | `eg_xval` |

Three groups, one chapter each: doubt (`probs`, `odd`, `trust`, `audit`);
explain (`why`, `card`, `ask`); change (`changes`, `flip`, `plan`).

## The student challenge (chapter 8)

1. Find a data set that gives example data for a domain.
2. From that domain, write the wish as a customer sentence. Not an algorithm name.
3. Define how you will know the wish worked. This differs from wish to wish.
4. Find any knowledge the wish needs that is not in the data. Example: a car
   yard asks "which cars are unusual?". That needs a business definition of
   "unusual", such as "costs more than other cars like it". Prudence check: if
   this extra knowledge is elaborate, you have the wrong data, or you cannot
   ask this wish.
5. Check that the current code cannot already grant the wish.
6. Build it with the least new code. Add one panel row.
7. Write an automatic check that the wish is granted, e.g. compare against a
   gold standard that you define here.
8. Compare with an established baseline, using `same`.
9. Report three numbers: new lines of code; existing functions reused; result
   against the baseline. Nothing the old commands print may change.

Worked example: model repair. `flip` and `plan` change the row. Repair changes
the model: the card called a row wrong, so fix the card (add the row with its
true class, or adjust the points on the cells that voted wrong; `why` finds
them). Baselines: retrain from scratch; ripple-down rules. A third design to
list: keep the card and put ripple-down exceptions on top of it.

Wishes not yet coded: unlearning (remove a row's effect); streaming and drift;
active learning (which row to label next; `ask` picks columns, not rows);
cost-sensitive calls and costed moves in `flip`; fairness (does a protected
column change the verdict?); stability across seeds; imputation of a missing
cell; regression and optimization on the `+`/`-` goal columns (parsed, never
used); transfer to another csv; compression (fewest rows, same card); certify
(a significance test, not only mean and sd); mislabel detection; ensembles of
cards; hard rules as a filter over clusters; plus the lists in Background.

## The larger experiment (from the seai26f project)

Hypothesis: the skills are one machine wearing many hats, so a well-factored
library is extended with less new code and fewer errors. Rival: each skill is a
separate problem, and factoring buys nothing. Test: new code per step, seven
ways (LLM on plain Python, scikit-learn, or the small library, each with and
without "reuse earlier skills"; plus a human). Each trial starts with no memory
of earlier trials. Falling bars support the hypothesis; flat bars support the
rival. Honest negative results count.

To evaluate wishable itself, score three things on held-out wishes: coverage
(share that map to something), correctness (the answer fits the wish asked),
honest refusal (says "can't" when the operators cannot do it). Student wish
lists are candidate data: re-tag them blind with "none" allowed, and check
ethics approval before using student work in a paper.

History: in 1996 abduction had a checker but could not generate candidates fast
enough. LLMs now propose; symbolic tools check.

## Beyond tables: details for chapter 9

- Hook A, words to table: tokenize, keep the top N words by tf-idf, one
  lower-case present/absent column per word. No change to the model. Baseline:
  multinomial or complement naive Bayes; tf-idf plus logistic regression.
  Raise `top` for text; absent words also vote, which can swamp long texts.
- Hook B, embedding to table: one upper-case numeric column per dimension. It
  runs, but `why`, `ask` and `flip` lose their meaning, and correlated
  dimensions strain the independence assumption. Better: cluster the embeddings
  and use the cluster id as one symbolic column, named by its common words.
- Exercise: build A then B on the same text. Compare accuracy, then count how
  many services still give an answer a person can act on.
- Attribution names: occlusion (leave one out); LIME and SHAP (sampled
  occlusion); integrated gradients; HotFlip and TextFooler (`flip` for text);
  embedding inversion. Smaller views of a layer: probe, concept activation
  vector, sparse autoencoder features, bottleneck. A layer's vector is its
  hidden state (activations).
- Watch only the card's `top` columns, not the whole space. Per-word vote =
  drop in card score when that word is removed: n+1 embedding calls for n words.
  Baseline: LIME's text explainer; do the top five words agree, and at what cost?
- Cautions: mutated inputs can be unnatural; attribution explains encoder plus
  card together, so report the card's accuracy beside every explanation.

## Build details

- CLI gap: the TUI can edit a cell but the CLI can only pick a row by number.
  Add `-set NAME=value`. On quit, print every command shown: a replay script and
  a regression test.
- `tui0.py` counts which services are called: data on which wishes people make.
- Pamphlet build: a call graph from Python's `ast` (who calls whom, both
  directions) gives a reading order and the reuse numbers. Not part of the TUI.
- Status line `file:line` is clickable in many terminals; `$EDITOR +line file`
  as a fallback.
- LaTeX: build with Tectonic (one binary, all platforms, fetches packages as
  needed). No shell-escape and no minted. Code: `listings`, included from the
  files by named markers, not line numbers. Screens: the Makefile turns
  (style, text) spans into `\textcolor` inside a `fancyvrb` block. Font: ship
  one mono font with box-drawing characters in the repo and load it by path.
  No Lua-only packages. References: one .bib, BibTeX (not biber); each entry has
  a url and a "% XXX to be checked" comment until someone checks it.
- Lesson for the doubt chapter: naive Bayes ranks well but its probabilities are
  pushed toward 0 and 1. Calibrating them is a ready exercise.
- Feel-good exercises, e.g.: set `bins` from 7 to 3 and watch the card shrink;
  change the `strange` threshold and watch a doubt appear; add a row-count panel.
- Tidy before students read: the header of `nb.py` calls it "rung 1" though it
  already does several later rungs; `-tui2` imports a file that is not there.
- Build one thin slice first: chapter 0, chapter 3, `tui0.py`, `tui3.py`, the
  Makefile, one LaTeX spread. Then repeat.

## To apply this to another learner

Replace `x.py` and the wish list. Keep `tui0.py` unchanged. If `tui0.py` has to
change for the new learner, that is a finding: write down what was missing.
