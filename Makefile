# wishable: "Wishes That Work". One Makefile for the whole repo.
# Each subdir's Makefile is one line, "include ../Makefile", so every
# target below works from anywhere. Students do not need make at all:
#   cd ch5; ./doubt.py
SHELL := bash
.SILENT:

Here := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
PY   := python3 -B
Code := $(wildcard $(Here)/lib/*.py $(Here)/ch*/*.py $(Here)/tools/*.py)
Pdf  := $(Here)/docs/wishable.pdf
Open := $(shell [ $$(uname) = Darwin ] && echo open || \
          { command -v wslview || command -v xdg-open; })

E := $(shell printf '\033')#   colours: $R red ... $X back to normal
R := $(E)[31m
Y := $(E)[33m
C := $(E)[36m
X := $(E)[0m

##
## wishable: Wishes That Work
## usage: make [option]      (from the repo's root, or any subdir)
##

# A rule shows in help if it reads:   name: deps ## topic ## help text
help: ## start ## show this help
	printf "$R"; sed -n 's/^##//p' $(MAKEFILE_LIST); printf "$X"
	awk -F' *## *' '/^[a-z~$$]/ && NF == 3 { sub(/:.*/, "", $$1); \
	   if ($$2 != t) printf "$(C)%s$(X)\n", t = $$2; \
	   printf "  $(Y)%-12s$(X) %s\n", $$1, $$3 }' $(MAKEFILE_LIST)

check: ## start ## the repo's rules: curses only in tui.py, 75 chars, all run
	cd $(Here); \
	echo "only lib/tui.py may import curses:"; \
	! grep -ln "import.*curses" lib/nb.py ch*/*.py || exit 1; \
	echo "screens must not reach into the model, or do its arithmetic:"; \
	! grep -n "m\.card\|m\.t\.\|round(10" lib/tui.py ch*/*.py || exit 1; \
	echo "code lines at most 75 characters wide:"; \
	$(PY) -c 'import sys; bad = [f"{f}:{i}" for f in sys.argv[1:] \
	  for i, s in enumerate(open(f), 1) if len(s.rstrip("\n")) > 75]; \
	  print(*bad, sep="\n"); sys.exit(bool(bad))' $(Code) || exit 1; \
	echo "every chapter's commands run:"; \
	for f in ch*/*.py; do (cd $$(dirname $$f) && \
	  $(PY) $$(basename $$f) -h > /dev/null) || exit 1; done; echo ok

pdf: $(Pdf) ## pamphlet ## build docs/wishable.pdf (needs tectonic)

view: $(Pdf) ## pamphlet ## build it, then open it
	$(Open) $(Pdf)

clean: ## pamphlet ## empty var/ (all of it is made by make)
	rm -f $(Here)/var/*

$(Here)/var/facts.tex: $(Code) $(Here)/data/diabetes.csv
	cd $(Here) && $(PY) tools/gen.py

$(Pdf): $(Here)/wishable.tex $(Here)/var/facts.tex $(Here)/docs/genie.png
	cd $(Here) && tectonic --outdir var wishable.tex 2>&1 | \
	  grep -v "^note: \|Underfull\|Overfull" ; \
	cp $(Here)/var/wishable.pdf $(Pdf); echo "made $(Pdf)"

pdfs: $(patsubst %.py,$(HOME)/tmp/%.pdf,$(wildcard *.py)) ## print ## *.py here to ~/tmp/*.pdf

~/tmp/X.pdf: ## print ## X.py to ~/tmp/X.pdf: colour, 2 columns, line numbers

$(HOME)/tmp/%.pdf: %.py
	mkdir -p $(dir $@)
	a2ps -q -Br -M letter -l 80 --columns 2 --line-numbers=1 \
	  --borders=no --pro=color --pretty-print=python \
	  --header="" --left-footer="$<" --right-footer="page %s./%s#" \
	  -o - $< | ps2pdf - $@
	$(Open) "$@"

diff: ## git ## stage every change; claude writes a one-line summary of it
	cd $(Here) && git add -A
	cd $(Here); if git diff --cached --quiet; \
	then echo "nothing to commit"; \
	else { git diff --cached --stat; git diff --cached | head -400; } | \
	  claude -p --tools "" -- \
	  'one-line commit message, imperative, under 60 chars, no quotes'; fi

push: ## git ## commit every change (msg="..." or diff's summary), push
	cd $(Here) && git add -A
	cd $(Here); if git diff --cached --quiet; \
	then echo "nothing to commit"; \
	else m="$(msg)"; m="$${m:-$$($(MAKE) -s diff)}"; \
	     read -p "msg [$$m]: " r; git commit -q -m "$${r:-$$m}"; fi
	cd $(Here) && git push && git status -sb

.PHONY: help check pdf view clean pdfs diff push ~/tmp/X.pdf
