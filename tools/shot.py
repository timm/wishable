#!/usr/bin/env -S python3 -B
# shot.py : draw a chapter's screen into a fake window, then write it as
# coloured LaTeX (fancyvrb with \textcolor), so screens in the pamphlet
# are text made by make, never images.
#   shot.py ch5/doubt.py KEYS [WIDTH HEIGHT] > build/x.tex
# KEYS are the screen's keys, plus U D L R for the arrows and V for tab.
import curses, importlib.util, os, sys
FILE, KEYS = sys.argv[1:3]
W, H = (int(x) for x in (sys.argv[3:5] or [110, 20]))
sys.argv[1:] = []
curses.color_pair = lambda n: n << 8         # no terminal: keep the number
spec = importlib.util.spec_from_file_location("chapter", FILE)
chapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chapter)             # this also finds ../lib
import tui

class Scr:
  "Just enough of a curses window: a grid of (char, attr)."
  def __init__(s, h, w): s.h, s.w = h, w; s.erase()
  def getmaxyx(s): return s.h, s.w
  def erase(s): s.g = [[(" ", 0)] * s.w for _ in range(s.h)]
  def refresh(s): pass
  def addstr(s, y, x, t, attr=0):
    for j, c in enumerate(t):
      if x + j < s.w: s.g[y][x + j] = (c, attr)

COLOUR = {0: "fg", tui.RED: "red", tui.GREEN: "green",
          tui.CYAN: "cyan", tui.YELLOW: "yellow"}
def tex(c):
  return {"\\": "\\textbackslash{}", "{": "\\{", "}": "\\}"}.get(c, c)

def style(a, s):
  "One run of characters with one attribute, as LaTeX."
  if a == 0: return s
  ink = COLOUR.get((a >> 8) & 0xff, "fg")
  if a & curses.A_DIM: ink = "dim"
  if a & curses.A_BOLD: s = f"\\textbf{{{s}}}"
  if a & curses.A_REVERSE: return f"\\rv{{{ink}}}{{{s}}}"  # ink behind
  return f"\\textcolor{{{ink}}}{{{s}}}"

def latex(scr):
  out = []
  for row in scr.g:
    while row and row[-1] == (" ", 0): row = row[:-1]
    line, run, a0 = "", "", None
    for c, a in row + [("", -1)]:
      if a != a0 and run: line += style(a0, run); run = ""
      run += tex(c); a0 = a
    out += [line]
  return "\n".join(out)

if __name__ == "__main__":
  ui = tui.Ui(chapter.app); scr = Scr(H, W)
  K = {"U": curses.KEY_UP, "D": curses.KEY_DOWN, "L": curses.KEY_LEFT,
       "R": curses.KEY_RIGHT, "V": 9}
  for c in KEYS: tui.press(ui, K.get(c, ord(c)))
  ui.flash = None                    # a test's flash would hide the row
  tui.draw(scr, ui)
  print("\\begin{term}\\begin{screen}\n" + latex(scr) +
        "\n\\end{screen}\n\\end{term}")
