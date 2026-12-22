# wishable
converting user wishes into running ai

## Install

You need Python 3.9 or later, and git. Nothing else on Mac or Linux.

    git clone https://github.com/timm/wishable
    cd wishable/ch1
    python3 major.py          # q quits

On Windows, the screens need one package first:

    pip install windows-curses

For more data (over 100 csv files, same format), get `moot`, next to
this repo, and point any chapter at one of its files:

    git clone https://github.com/timm/moot
    python3 major.py -file ../../moot/classify/soybean.csv

## Use it

Python 3, standard library only. Pick a chapter, go to its folder, run
its one file, then edit it:

    cd ch5
    python3 doubt.py                          # the screen
    python3 doubt.py -row 11 -trust           # the same answer, no screen
    python3 doubt.py -file ../data/car.csv    # another data set

| path | what |
|---|---|
| `ch1/` .. `ch9/` | one file per chapter: loads the one before, adds its own bits |
| `lib/tui.py` | the screen every chapter shares (the only file using curses) |
| `lib/nb.py` | the learner and its services; `lib/cli.py` reads settings |
| `data/` | csv files: row 1 names the columns; the class ends in `!` |

## Build the pamphlet

    make           # help: every target, by topic
    make pdf       # var/ (screens, code, counts), then docs/wishable.pdf
    make view      # build it, then open it
    make check     # curses only in tui.py; no model reach-ins; 75 chars
    make pdfs      # print the *.py here to ~/tmp/*.pdf (needs a2ps)
    make install   # any platform: etc/ configs; clone moot
    make mac       # macOS only: brew tools (pypy3, a2ps, rg, fzf), Skim
    make sh        # bash with our prompt and aliases; vi = clean nvim

Every subdir's Makefile is one line that includes the root one
(`include ../Makefile`, or `include ../../Makefile` two levels down),
so these work from anywhere in the repo.

Needs Tectonic. Everything else is in this repo.

| path | what |
|---|---|
| `wishable.tex` | the pamphlet: the only hand-written text |
| `tools/` | `gen.py` makes `var/`; `shot.py` turns a chapter's screen into coloured LaTeX; `snip.py` cuts code out by function name |
| `exp/` | experiments behind the numbers in chapters 4, 6, 8, and their saved results |
| `docs/` | `wishable.pdf`, built, committed for readers |
| `var/` | scratch: made by `make`, emptied by `make clean`, not in git |
