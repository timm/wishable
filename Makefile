# wishable: "Wishes That Work". One Makefile for the whole repo.
# Each subdir's Makefile is one line that includes this one directly
# ("include ../Makefile", "include ../../Makefile", ...), so every
# target below works from anywhere. Default configs live at the end as
# define blocks; `make install` writes any missing ones to etc/. They
# are yours to tinker with: make never overwrites them.
# To get a default back: rm etc/FILE; make install Students do not need make at all:
#   cd ch5; ./doubt.py
SHELL := bash
.SILENT:

Here := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
export Cache ?= $(Here)/.cache#  state only: history, undo, swap
export BASH_SILENCE_DEPRECATION_WARNING=1#  macOS: no "use zsh" nag
Etc  := $(Here)/etc
Etcs := $(addprefix $(Etc)/,bashrc nvim.lua cheat)
Moot ?= $(Here)/../moot#  100+ more csv files; README expects it here
Brews := python pypy3 a2ps ghostscript neovim tectonic entr gawk \
         ripgrep fd fzf zoxide bat eza
PY   := python3 -B
Code := $(wildcard $(Here)/lib/*.py $(Here)/ch*/*.py $(Here)/tools/*.py)
Pdf  := $(Here)/docs/wishable.pdf
Open := $(shell [ $$(uname) = Darwin ] && echo open || \
          { command -v wslview || command -v xdg-open; })
View := $(shell [ -d /Applications/Skim.app ] && echo open -a Skim || \
          echo $(Open))
# Skim keeps showing the old pdf after a rebuild, so tell it to reload
Fresh := [ ! -d /Applications/Skim.app ] || osascript -e \
          'tell application "Skim" to revert front document' > /dev/null 2>&1 || true

E := $(shell printf '\033')#   colours: $R red ... $X back to normal
R := $(E)[31m
Y := $(E)[33m
C := $(E)[36m
D := $(E)[2m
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

install: $(Etcs) ## start ## any platform: write missing etc/ configs; clone moot
	[ -d $(Moot) ] || git clone https://github.com/timm/moot $(Moot)
	echo "$(D)ok: etc/ configs, $(abspath $(Moot))$(X)"

mac: install ## start ## macOS only: brew tools (pypy3 a2ps rg fzf ..), Skim, newest python
	[ $$(uname) = Darwin ] || { echo "make mac is macOS only"; exit 1; }
	command -v brew > /dev/null || { echo "needs brew: https://brew.sh"; exit 1; }
	for p in $(Brews); do brew list --formula $$p > /dev/null 2>&1 || \
	  { echo "$(C)brew install $$p$(X)"; brew install $$p; }; done
	[ -d /Applications/Skim.app ] || brew install --cask skim
	brew upgrade python || true

sh: $(Etcs) ## start ## bash with our prompt and aliases; vi = clean nvim
	bash --rcfile $(Etc)/bashrc -i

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
	$(View) $(Pdf); $(Fresh)

.PHONY: pilot book
book: pilot $(Pdf) ## pamphlet ## the book so far: opening, new chapter 1, appendix
	cd $(Here)/var && rm -f bk-*.pdf && \
	  pdfseparate -f 1 -l 2 $(Pdf) bk-a%02d.pdf && \
	  n=$$(pdfinfo $(Pdf) | awk '/Pages/ {print $$2}') && \
	  a=$$(for i in $$(seq 1 $$n); do pdftotext -f $$i -l $$i $(Pdf) - | \
	       grep -q "^A Appendix" && echo $$i; done | tail -1) && \
	  pdfseparate -f $$a -l $$n $(Pdf) bk-c%02d.pdf && \
	  pdfunite bk-a*.pdf lib.pdf bk-c*.pdf $(Here)/docs/book.pdf
	echo "made $(Here)/docs/book.pdf"; $(View) $(Here)/docs/book.pdf; $(Fresh)

pilot: ## pamphlet ## new-style chapter 1 (enuf.lib) to docs/pilot-lib.pdf
	cd $(Here) && $(PY) pilot/gen.py lib && \
	  tectonic --outdir var pilot/lib.tex 2>&1 | \
	  grep -v "^note: \|Underfull\|Overfull" ; \
	cp $(Here)/var/lib.pdf $(Here)/docs/pilot-lib.pdf; \
	echo "made $(Here)/docs/pilot-lib.pdf"

clean: ## pamphlet ## empty var/ (all of it is made by make)
	rm -f $(Here)/var/*

$(Here)/var/facts.tex: $(Code) $(Here)/data/diabetes.csv
	cd $(Here) && $(PY) tools/gen.py

$(Pdf): $(Here)/wishable.tex $(Here)/var/facts.tex $(Here)/docs/cycle.png
	cd $(Here) && tectonic --outdir var wishable.tex 2>&1 | \
	  grep -v "^note: \|Underfull\|Overfull" ; \
	cp $(Here)/var/wishable.pdf $(Pdf); echo "made $(Pdf)"

# Which files, in what order: a dir's Makefile can set this before its include
Pys ?= $(wildcard *.py)
# Lines per column: room for the longest file, so none spills (113 or more)
Long = $(shell wc -l $(Pys) | awk '$$2 != "total" && $$1 > n {n = $$1} \
         END {print (n > 111 ? n + 2 : 113)}')

pdfs: ## print ## the *.py here, side by side (one per column), to ~/tmp/DIR.pdf
	[ -n "$(Pys)" ] || { echo "no *.py in $(CURDIR): cd to ch1, lib, tools .. first"; exit 1; }
	mkdir -p $(HOME)/tmp
	a2ps -q -Br -M letter -l 82 -L $(Long) --columns 3 --line-numbers=1 \
	  --borders=no --pro=color --pretty-print=python -A fill \
	  --header="" --left-footer="$(Pys)" --right-footer="page %s./%s#" \
	  -o - $(Pys) | ps2pdf - $(HOME)/tmp/$(notdir $(CURDIR)).pdf
	echo "made $(HOME)/tmp/$(notdir $(CURDIR)).pdf"
	$(View) $(HOME)/tmp/$(notdir $(CURDIR)).pdf; $(Fresh)

~/tmp/X.pdf: ## print ## X.py to ~/tmp/X.pdf: colour, 2 columns, line numbers

$(HOME)/tmp/%.pdf: %.py
	mkdir -p $(dir $@)
	a2ps -q -Br -M letter -l 80 --columns 2 --line-numbers=1 \
	  --borders=no --pro=color --pretty-print=python \
	  --header="" --left-footer="$<" --right-footer="page %s./%s#" \
	  -o - $< | ps2pdf - $@
	echo "made $@"; $(View) "$@"; $(Fresh)

loc: ## code ## lines per file, smallest first
	cd $(Here) && wc -l lib/*.py ch*/*.py tools/*.py | sort -n

watch: ## code ## rerun "make check" each time a .py is saved (needs entr)
	cd $(Here) && ls lib/*.py ch*/*.py tools/*.py | entr -c $(MAKE) -s check

# claude is not always on make's PATH, and lives in different places on
# different machines: take the first of these that can run. Or set
# CLAUDE=/path/to/claude.
Claude = for c in "$$CLAUDE" claude $$HOME/.local/bin/claude \
	   $$HOME/.claude/local/claude /opt/homebrew/bin/claude \
	   /usr/local/bin/claude $$HOME/.npm-global/bin/claude \
	   $$HOME/bin/claude; do \
	   [ -n "$$c" ] && command -v "$$c" 2> /dev/null && break; done

diff: ## git ## stage every change; claude writes a one-line summary of it
	cd $(Here) && git add -A
	cd $(Here); if git diff --cached --quiet; \
	then echo "nothing to commit"; \
	else { git diff --cached --stat; git diff --cached | head -400; } | \
	  { c=$$($(Claude)); [ -n "$$c" ] || \
	      { echo "no claude found; give msg=\"...\"" >&2; exit 0; }; \
	    "$$c" -p --tools "" -- \
	    'one-line commit message, imperative, under 60 chars, no quotes'; }; fi

push: ## git ## commit every change (msg="..." or diff's summary), push
	cd $(Here) && git add -A
	cd $(Here); if git diff --cached --quiet; \
	then echo "nothing to commit"; \
	else m="$(msg)"; m="$${m:-$$($(MAKE) -s diff)}"; \
	     read -p "msg [$$m]: " r; git commit -q -m "$${r:-$$m}"; fi
	cd $(Here) && git push && git status -sb

zap: ## config ## delete etc/ configs (your edits too) and $(Cache)
	[[ "$(Cache)" == $(Here)/* ]] || { echo "Cache=$(Cache)? not zapping"; exit 1; }
	echo "zap deletes your etc/ configs (and all your edits to them),"
	echo "and $(Cache) (bash history, undo, swap). No undo."
	read -p "Really zap? [y/N] " a; [[ $$a == y ]] || exit 1
	read -p "Sure? Type zap to go ahead: " a; [[ $$a == zap ]] || exit 1
	rm -rf "$(Cache)" $(Etcs); echo "zapped; make install = defaults"

defaults: ## config ## save etc/ configs as the Makefile's defaults (its define blocks)
	for f in $(Etcs); do n=$$(basename $$f); \
	  if grep -qE '\\$$|^(define|endef)' $$f; then \
	    echo "skipped $$n: a line ends in \\ or starts define/endef"; continue; fi; \
	  awk -v n="$$n" -v f="$$f" '$$0 == "define " n { print; \
	    while ((getline l < f) > 0) print l; skip = 1; next } \
	    skip && $$0 == "endef" { skip = 0 } !skip' $(Here)/Makefile > $(Here)/.Makefile.new \
	  && mv $(Here)/.Makefile.new $(Here)/Makefile; done; echo "defaults saved"

#-- etc/FILE = the define block FILE, written once, never overwritten --
# $(value) keeps the block verbatim: $, #, blank lines (not a final \)
$(Etc)/%: export Body = $(value $*)
$(Etc)/%: ; mkdir -p $(Etc); printf '%s\n' "$$Body" > $@

.PHONY: help install mac sh check pdf view clean pdfs loc watch diff push \
        zap defaults ~/tmp/X.pdf

# ──────────────────────────────────────────────────────────────

define bashrc
# default from wishable/Makefile: tinker away (rm me to restore)
d=$(dirname "${BASH_SOURCE[0]}")              # repo root; no .git? etc/..
export Here=$(git -C "$d" rev-parse --show-toplevel 2>/dev/null || (cd "$d/.." && pwd))
export Cache=${Cache:-$Here/.cache}       # state: history, undo, swap
mkdir -p $Cache/undo $Cache/swap $Cache/backup

export HISTFILE=$Cache/bash_history
export HISTCONTROL=ignoredups
export EDITOR="nvim --clean -u $Here/etc/nvim.lua"

alias vi='$EDITOR'
stty -ixon 2>/dev/null                  # frees C-s, C-q for the editors
#
# colour ls: GNU (linux, wsl) or BSD (mac)
ls --color=auto -d . >/dev/null 2>&1 && alias ls="ls --color=auto" || alias ls="ls -G"
alias gs="git status -sb"
alias gl="git log --oneline --graph -12"
alias ..="cd .."
#
# every ## make rule is a command here; not sh, diff, install (they shadow
# real commands), not zap or mac, not pdfs (it works on the folder you are in)
for t in $(awk -F: '/^[a-z]+:.*##/ && !/^(sh|zap|diff|install|mac|pdfs):/ {print $1}' $Here/Makefile); do
  alias $t="make -C $Here $t"
done

shopt -s autocd 2>/dev/null              # bare dir name = cd
# prompt: parent/dir (branch*) -- star = dirty working tree
_p() {
  local b=$(git branch --show-current 2>/dev/null) s=
  if [ -n "$b" ]; then
    [ -n "$(git status --porcelain 2>/dev/null)" ] && s="*"
    b=" \[\033[33m\]($b$s)"
  fi
  PS1="\[\033[36m\]$(basename "${PWD%/*}")/\W$b\[\033[0m\]> "
}

PROMPT_COMMAND=_p
#
# modern tools, each only if installed (on a mac, make mac gets them).
# grep and find stay themselves: rg and fd take different flags.
have() { command -v "$1" >/dev/null 2>&1; }
have eza && alias ls="eza --group-directories-first" &&
  alias ll="eza -l --git" && alias tree="eza --tree --level=2"
have bat && alias cat="bat -pp"          # plain: no pager, no frame
have fd  && export FZF_DEFAULT_COMMAND="fd --type f"
have fzf && eval "$(fzf --bash 2>/dev/null)"  # C-r history, C-t file, alt-c cd
have fzf && vf() { local f; f=$(fzf --preview "bat --color=always {} 2>/dev/null || head -80 {}") && vi "$f"; }
have zoxide && export _ZO_DATA_DIR=$Cache/zoxide &&
  eval "$(zoxide init bash)"             # z NAME jumps; zi picks
cd $Here
c=$'\e['; m="s/{t}/${c}1;36m/g;s/{k}/${c}1;33m/g;s/{d}/${c}2m/g"
sed "$m;s/{x}/${c}0m/g" $Here/etc/cheat     # the menu, at startup
endef

define nvim.lua
-- default from wishable/Makefile: tinker away (rm me to restore)
vim.opt.expandtab   = true
vim.opt.shiftwidth  = 2
vim.opt.tabstop     = 2
vim.opt.number      = true
vim.opt.relativenumber = true       -- other lines: distance from here
vim.opt.wrap        = false
vim.opt.ignorecase  = true
vim.opt.smartcase   = true
vim.opt.colorcolumn = "75"
vim.opt.clipboard   = "unnamedplus"  -- yank <-> system clipboard
vim.opt.hlsearch    = true
vim.opt.inccommand  = "split"        -- :%s/old/new previews as you type
vim.opt.cursorline  = true           -- highlight the cursor's line
vim.opt.list        = true           -- show tabs and trailing spaces
vim.opt.undofile    = true
vim.opt.mouse       = "a"            -- click, drag splits, scroll
-- paths: from bashrc, else the repo root and its .cache/
local me   = vim.fn.fnamemodify(debug.getinfo(1, "S").source:sub(2), ":h")
local Here  = os.getenv("Here") or
             vim.fn.systemlist({"git", "-C", me, "rev-parse", "--show-toplevel"})[1]
local Cache = os.getenv("Cache") or Here .. "/.cache"
for _, d in ipairs({"undo", "swap", "backup"}) do vim.fn.mkdir(Cache .. "/" .. d, "p") end
vim.opt.undodir     = Cache .. "/undo"
vim.opt.directory   = Cache .. "/swap"
vim.opt.backupdir   = Cache .. "/backup"
-- status: grandparent/parent/file, then line/lines:col and percent
vim.opt.statusline  = "%{expand('%:p:h:h:t')}/%{expand('%:p:h:t')}/%t" ..
                      " %m %r %=%l/%L:%c %p%%"
vim.opt.laststatus  = 2              -- each split: its own bar, its file
vim.cmd [[autocmd BufReadPost * silent! normal! g`"]]
vim.cmd [[syntax on]]
vim.cmd [[colorscheme lunaperche]]
-- :Lex = file tree in a narrow left panel, no help text on top
vim.g.netrw_banner    = 0
vim.g.netrw_liststyle = 3            -- tree: folders open in place
vim.g.netrw_winsize   = 25           -- percent of the screen
-- splits: | beside, - below; ctrl-arrows move between them
vim.keymap.set("n", "|", ":vsplit<CR>")
vim.keymap.set("n", "-", ":split<CR>")
vim.keymap.set("n", "<C-Left>",  "<C-w>h")
vim.keymap.set("n", "<C-Right>", "<C-w>l")
vim.keymap.set("n", "<C-Up>",    "<C-w>k")
vim.keymap.set("n", "<C-Down>",  "<C-w>j")
-- alt-h: the menu; q closes it
local function menu()
  local lines = {}
  for _, l in ipairs(vim.fn.readfile(Here .. "/etc/cheat")) do
    lines[#lines + 1] = (l:gsub("{[tkdx]}", "")) end
  vim.cmd("botright new")
  vim.api.nvim_buf_set_lines(0, 0, -1, false, lines)
  vim.cmd("resize 13")
  vim.bo.buftype, vim.bo.modifiable = "nofile", false
  vim.wo.number, vim.wo.colorcolumn = false, ""
  vim.fn.matchadd("Title",     [[wishable]])
  vim.fn.matchadd("Statement", [[\v(alt|ctrl)-\S+|^ +[|-] ]])
  vim.fn.matchadd("Function",  [[\v<(vi|help|check|pdf|view|pdfs|loc|watch|push)>]])
  vim.fn.matchadd("Comment",   [[\v\(.{-}\)|─+]])
  vim.keymap.set("n", "q", ":close<CR>", {buffer = true})
end
vim.keymap.set("n", "<A-h>", menu)
endef

define cheat
{t}wishable{x} {d}─────────────────────────────────────────────{x}

 {d}edit{x}    {k}vi{x} FILE      nvim, our setup

 {d}menu{x}    {k}alt-h{x}        this menu {d}(q closes it){x}

 {d}split{x}   {k}|{x} beside   {k}-{x} below
         {k}ctrl-arrows{x} move between splits

 {d}files{x}   {k}:Lex{x}         file tree beside {d}(:q closes it){x}

 {d}find{x}    {k}vf{x} fuzzy-pick a file to edit   {k}z{x} NAME jump dir   {k}rg{x} {k}fd{x} {k}ll{x} {k}tree{x}

 {d}make{x}    {k}help{x} {k}check{x} {k}pdf{x} {k}view{x} {k}loc{x} {k}watch{x} {k}push{x} {d}(plain commands too){x}
         {k}make pdfs{x}    print the *.py here, open in Skim
{d}────────────────────────────────────────────────────{x}
endef
