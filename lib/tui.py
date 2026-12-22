#!/usr/bin/env -S python3 -B
# tui.py : the one screen every chapter uses; the only file that imports
# curses. A chapter makes an App of its own few bits, then calls run().
#
#   ┌ side ─────┐┌ info ──────────────────┐   side: one row, as a form
#   │           │└────────────────────────┘         f: its cells filter
#   │           │                             info: the verdict; a test's
#   │           │ menu: 1 why │ 2 card ...          flash shows here
#   │           │┌ main ──────────────────┐   menu: a tab per view
#   │           ││                        │   main: the view picked
#   └───────────┘└────────────────────────┘
#    keys: every key you can press (made from the key tables below)
#    tagline: the same answer without the screen; while you type,
#             the prompt borrows this line
import curses, locale, sys, time
from types import SimpleNamespace as o
from cli import cli

RED, GREEN, CYAN, YELLOW = 1, 2, 3, 4
SPEEDS = [2, 1, .5, .25, .1, 0]      # auto-test: seconds per row

# -- the app : what a chapter supplies ------------------------------------
def App(**kw):
  "A chapter's bits. Leave a hook out and a plain default is used."
  return o(**(dict(
    name="", the=None,
    load=None,     # () -> m, the model
    rows=None,     # m -> the rows the form steps through
    cols=None,     # m -> the columns the form shows
    names=None,    # m -> every column's name
    values=None,   # (m, at) -> that column's values, in order
    show=lambda m, at, v: str(v),    # a value as text
    parse=None,    # (m, at, text) -> a value, or None
    truth=None,    # (m, row) -> its real label ("?" = unknown)
    guess=None,    # (m, row) -> the model's label. None: no test keys
    now=None,      # ui -> d, worked out once per redraw (d.best: label)
    info=None,     # (ui, d) -> lines for info
    note=None,     # (ui, d, at) -> (text, colour) right of a cell
    foot=None,     # (ui, d) -> lines under the form
    views=[],      # [(name, (ui, d) -> lines, command, function)]
    keys=[],       # [(label, help, keys, (ui, k) -> ...)]
    tagline=None,  # (ui, d) -> text; default: the view's command
    mark="")       # a watermark, top right (e.g. "to be changed")
    | kw))

def extend(app, views=(), keys=(), **kw):
  "A later chapter: an earlier app, plus new views, keys and hooks."
  return o(**(vars(app) | kw | dict(views=app.views + list(views),
                                    keys=app.keys + list(keys))))

# -- state ----------------------------------------------------------------
def Ui(app):
  ui = o(app=app, m=app.load(), i=0, cur=0, view=0, score={},
         flash=None, due=0, running=False, speed=2,
         lw=None, vh=None, geo=(44, 6))                  # pane sizes
  ui.where, ui.kept = {}, every(ui)                      # the filter
  return fresh(keep(ui, asked(app, ui.m)))

def every(ui): return ui.app.rows(ui.m)     # all rows
def rows(ui): return ui.kept                # those the filter keeps
def cols(ui): return ui.app.cols(ui.m)
def here(ui): return cols(ui)[ui.cur]       # the column at the cursor

def fresh(ui):
  "(Re)load row i into the form, dropping any edits."
  ui.i %= len(rows(ui)); ui.row = rows(ui)[ui.i][:]; return ui

def now(ui):
  return (ui.app.now(ui) if ui.app.now else
          o(best=ui.app.guess(ui.m, ui.row)))

def right(ui, row):
  "Did the model get this row? None if its label is unknown."
  real = ui.app.truth(ui.m, row)
  return None if real == "?" else ui.app.guess(ui.m, row) == real

def mark(ui, pause=.6):
  "Test the form: flash right or wrong; tick() then moves on."
  if (ok := right(ui, ui.row)) is not None:
    ui.flash = ui.score[ui.i] = ok; ui.due = time.time() + pause

def tick(ui):
  "Often: end a flash, step to the next row, auto-test. True = redraw."
  if ui.flash is not None and time.time() >= ui.due:
    ui.flash = None
    if ui.i + 1 < len(rows(ui)): ui.i += 1; fresh(ui)
    else: ui.running = False
    if ui.running: mark(ui, SPEEDS[ui.speed])
    return True
  if ui.running and ui.flash is None:
    mark(ui, SPEEDS[ui.speed]); return True

# -- filter : the form as a query. Cells with a value must match; "?"
# is any. Every view then works on rows(ui), not every(ui) --------------
def read(app, m, at, s):
  "Typed text as a value of column at; None if it is not one."
  if s == "?": return s
  return (app.parse(m, at, s) if app.parse else
          next((v for v in app.values(m, at)
                if s in (str(v), app.show(m, at, v))), None))

def asked(app, m, s=None):
  "Text such as 'AGE=50 sex=male' (default: -where) as {column: value}."
  s = getattr(app.the, "where", "") if s is None else s
  names, out = app.names(m), {}
  for name, v in (word.split("=") for word in s.split()):
    at = names.index(name)
    if (v := read(app, m, at, v)) not in (None, "?"): out[at] = v
  return out

def select(rows, where):
  "The rows that agree with every cell of the filter."
  return [r for r in rows if all(r[at] == v for at, v in where.items())]

def chosen(app, m):
  "Without the screen: the rows that -where keeps."
  return select(app.rows(m), asked(app, m))

def keep(ui, where):
  "Set the filter (unless no row agrees), and go to its first row."
  if kept := select(every(ui), where):
    ui.where, ui.kept, ui.i = where, kept, 0
    ui.score, ui.running = {}, False
  return ui

def sift(ui, k):
  keep(ui, {at: ui.row[at] for at in cols(ui) if ui.row[at] != "?"})
def clear(ui, k): keep(ui, {}); blank(ui, k)

def pct(n, d): return f"{100 * n / max(1, d):.0f}%"
def bar(n, d, w=20): return "█" * round(w * n / max(1, d))

# -- keys : (label, help, keys, do). do(ui, k) may return "quit", or
# (prompt, then) to read a line and call then(ui, line) -----------------
U, D = curses.KEY_UP, curses.KEY_DOWN
L, R = curses.KEY_LEFT, curses.KEY_RIGHT
SL, SR = curses.KEY_SLEFT, curses.KEY_SRIGHT
def K(s): return tuple(map(ord, s))

def move(ui, k):
  ui.cur = (ui.cur + (1 if k in (D, ord("j")) else -1)) % len(cols(ui))

def step(ui, k):
  "Left or right: the next value for the cursor's cell (shift: 5 on)."
  at = here(ui); vs = ["?"] + list(ui.app.values(ui.m, at))
  n = 5 if k in (SL, SR) + K("HL") else 1
  d = n if k in (R, SR) + K("lL") else -n
  j = vs.index(ui.row[at]) if ui.row[at] in vs else 0
  ui.row[at] = vs[max(0, min(len(vs) - 1, j + d))]   # vs[0]: unknown

def typed(ui, s):
  "A typed value for the cell under the cursor (ignored if not one)."
  at = here(ui)
  if (v := read(ui.app, ui.m, at, s)) is not None: ui.row[at] = v

def goto(ui, s):
  if s.isdigit(): ui.i = int(s) - 1; fresh(ui)

def unknown(ui, k): ui.row[here(ui)] = "?"
def blank(ui, k): ui.row = ["?"] * len(ui.row)
def undo(ui, k): fresh(ui)
def other(ui, k): ui.i += 1 if k == ord("n") else -1; fresh(ui)
def test(ui, k): ui.running = False; mark(ui)
def auto(ui, k): ui.running = not ui.running
def faster(ui, k):
  ui.speed = max(0, min(len(SPEEDS) - 1,
                        ui.speed + (1 if k in K("+=") else -1)))
def everything(ui, k):
  ui.running = False
  ui.score = {j: ok for j, r in enumerate(rows(ui))
              if (ok := right(ui, r)) is not None}
def reset(ui, k): ui.running = False; ui.score = {}
def view(ui, k):
  n = max(1, len(ui.app.views))
  ui.view = (ui.view + 1) % n if k == 9 else min(n, k - ord("0")) - 1
def wider(ui, k): ui.lw = ui.geo[0] + (2 if k == ord(">") else -2)
def taller(ui, k): ui.vh = ui.geo[1] + (1 if k == ord("]") else -1)

FORM = [("↑↓", "cell", (U, D) + K("kj"), move),
        ("←→", "value", (L, R) + K("hl"), step),
        ("⇧←→", "5 values", (SL, SR) + K("HL"), step),
        ("⏎", "type", (10, 13, curses.KEY_ENTER),
         lambda ui, k: (ui.app.names(ui.m)[here(ui)] + ":", typed)),
        ("?", "unknown", K("?"), unknown), ("u", "undo", K("u"), undo),
        ("N", "blank", K("N"), blank), ("n/p", "row", K("np"), other),
        ("g", "goto", K("g"), lambda ui, k: ("row:", goto))]
TEST = [("t", "test", K("t"), test), ("␣", "auto", K(" "), auto),
        ("+/-", "speed", K("+=-_"), faster),
        ("T", "all", K("T"), everything),
        ("r", "reset", K("r"), reset)]
FILTER = [("f", "filter", K("f"), sift), ("c", "clear", K("c"), clear)]
SCREEN = [("tab", "view", (9,) + K("123456789"), view),
          ("<>", "width", K("<>"), wider),
          ("[]", "height", K("[]"), taller),
          ("q", "quit", K("q"), lambda ui, k: "quit")]

def table(ui):
  "Every key. A screen with nothing to guess has nothing to test."
  return (FORM + FILTER + (TEST if ui.app.guess else []) +
          ui.app.keys + SCREEN)

def press(ui, k):
  "One key: find it in the tables and do it."
  for *_, ks, do in table(ui):
    if k in ks: return do(ui, k)

def helps(ui, w):
  "The keys pane: every key in the tables, wrapped to fit."
  out, line = [], ""
  for label, word, *_ in table(ui):
    s = f"{label} {word}"
    if len(line) + len(s) + 2 > w - 1: out += [line]; line = ""
    line += ("  " if line else " ") + s
  return out + [line]

# -- drawing --------------------------------------------------------------
def put(scr, y, x, s, attr=0, width=None):
  "addstr that clips instead of crashing at the window's edge."
  h, w = scr.getmaxyx()
  if 0 <= y < h and 0 <= x < w:
    s = s[:max(0, min(width or w, w - x) - (y == h - 1))]
    try: scr.addstr(y, x, s, attr)
    except curses.error: pass

def ink(n, bold=False):
  try: return curses.color_pair(n) | (curses.A_BOLD if bold else 0)
  except curses.error: return 0      # no colours (e.g. under test)

def box(scr, y, x, h, w, title):
  put(scr, y, x, "┌" + "─" * (w - 2) + "┐")
  for j in range(1, h - 1):
    put(scr, y + j, x, "│"); put(scr, y + j, x + w - 1, "│")
  put(scr, y + h - 1, x, "└" + "─" * (w - 2) + "┘")
  put(scr, y, x + 2, f" {title} ", ink(CYAN, True))

def lines(scr, y, x, ls, h, w):
  for j, (s, c) in enumerate(ls[:h]): put(scr, y + j, x, s, ink(c), w)

def tally(ui):
  n, ok = len(ui.score), sum(ui.score.values())
  return ((f"tested {n} of {len(rows(ui))}: {ok} right "
           f"({100 * ok // n}%)" if n else "t tests this row") +
          (f"  auto {SPEEDS[ui.speed]}s" if ui.running else ""), YELLOW)

def side(scr, ui, d, h, w):
  m, app = ui.m, ui.app; names = app.names(m)
  edited = " (edited)" if ui.row != rows(ui)[ui.i] else ""
  box(scr, 0, 0, h, w, f"{app.name}: row {ui.i + 1} of "
                       f"{len(rows(ui))}{edited}")
  foot = ((app.foot(ui, d) if app.foot else []) +
          ([(f"filter: {len(rows(ui))} of {len(every(ui))} rows", YELLOW)]
           if ui.where else []) + ([tally(ui)] if app.guess else []))
  nw = max(len(names[at]) for at in cols(ui))
  for j, at in enumerate(cols(ui)[:h - 3 - len(foot)]):
    s, c = app.note(ui, d, at) if app.note else ("", 0)
    put(scr, j + 1, 1,                  # "=": the filter fixes this cell
        f"{' >'[j == ui.cur]}{names[at]:{nw}}{' ='[at in ui.where]}"
        f"{app.show(m, at, ui.row[at]):>13}",
        ink(YELLOW, True) if j == ui.cur else 0, w - 8)
    put(scr, j + 1, w - 7, f"{s:>6}", ink(c))
  lines(scr, h - 1 - len(foot), 2, foot, len(foot), w - 3)

def info(scr, ui, d, x, h, w, ls):
  box(scr, 0, x, h, w, "info")
  lines(scr, 1, x + 2, ls, h - 2, w - 3)
  if ui.flash is not None:           # the test's result, loudly
    real = ui.app.truth(ui.m, ui.row)
    s = ("  RIGHT  " if ui.flash else
         f"  WRONG: said {d.best}, really {real}  ")
    put(scr, h - 2, x + 1, s.center(w - 2), curses.A_REVERSE |
        ink(GREEN if ui.flash else RED, True), w - 2)

def menu(scr, ui, y, x, w):
  "A tab per view. If they do not fit, the others show just a number."
  names = [name for name, *_ in ui.app.views]
  full = sum(len(s) + 4 for s in names) < w
  for j, name in enumerate(names):
    s = f" {j + 1} {name} " if full or j == ui.view else f" {j + 1} "
    put(scr, y, x, s, curses.A_REVERSE if j == ui.view else
        curses.A_DIM, w); x += len(s) + 1

def draw(scr, ui):
  scr.erase(); h, w = scr.getmaxyx(); app = ui.app
  if h < 16 or w < 70:
    put(scr, 0, 0, f"need at least 70x16 (have {w}x{h})")
    return scr.refresh()
  d = now(ui); keys = helps(ui, w)
  ls = (app.info(ui, d) if app.info else
        [(f"guess: {d.best}", GREEN),
         (f"really: {app.truth(ui.m, ui.row)}", 0)])
  bot = h - len(keys) - 1                    # the panes end here
  lw = max(26, min(w - 40, ui.lw or min(44, w // 2 - 2)))
  vh = max(3, min(bot - 6, ui.vh or len(ls) + 2))
  ui.geo = lw, vh
  side(scr, ui, d, bot, lw); info(scr, ui, d, lw, vh, w - lw, ls)
  menu(scr, ui, vh, lw + 1, w - lw - 1)
  box(scr, vh + 1, lw, bot - vh - 1, w - lw,
      app.views[ui.view][0] if app.views else "main")
  lines(scr, vh + 2, lw + 2, (app.views[ui.view][1](ui, d)
                             if app.views else [("no views yet", 0)]),
        bot - vh - 3, w - lw - 3)
  if app.mark:
    put(scr, 0, w - len(app.mark) - 4, f" {app.mark} ",
        curses.A_REVERSE | ink(RED, True))
  for j, s in enumerate(keys):
    put(scr, bot + j, 0, s.ljust(w), curses.A_REVERSE)
  put(scr, h - 1, 0, " " + tagline(ui, d), curses.A_DIM)
  scr.refresh()

def tagline(ui, d):
  "The same answer without the screen: the view's command, its code."
  if ui.app.tagline: return ui.app.tagline(ui, d)
  if not ui.app.views: return ""
  _, _, cmd, f = ui.app.views[ui.view]; names = ui.app.names(ui.m)
  s = " ".join(f"{names[at]}={v}" for at, v in ui.where.items())
  i = next(j for j, r in enumerate(every(ui)) if r is rows(ui)[ui.i])
  cmd = cmd.format(i=i, where=f' -where "{s}"' if s else "")
  return f"$ {cmd}      code: {where(f)}"

def ask(scr, prompt):
  "Read one line on the tagline."
  h, w = scr.getmaxyx()
  put(scr, h - 1, 0, f" {prompt} ".ljust(w), curses.A_REVERSE)
  curses.echo(); curses.curs_set(1); scr.timeout(-1)
  try: return scr.getstr(h - 1, len(prompt) + 2, 20).decode().strip()
  except curses.error: return ""
  finally: curses.noecho(); curses.curs_set(0); scr.timeout(30)

def where(f):
  "file:line of a function, for the tagline."
  c = f.__code__
  return f"{c.co_filename.split('/')[-1]}:{c.co_firstlineno}"

# -- main -----------------------------------------------------------------
def run(app, g=None):
  "-x runs g's eg_x() instead; -key value sets the.key; then the screen."
  g, args = g or {}, [a.lstrip("-") for a in sys.argv[1:]]
  if any("eg_" + a in g or a == "h" for a in args):
    return cli(app.the, g)
  if args: cli(app.the, {})
  locale.setlocale(locale.LC_ALL, "")
  try: curses.wrapper(lambda scr: loop(scr, app))
  except KeyboardInterrupt: pass

def loop(scr, app):
  curses.curs_set(0); curses.use_default_colors()
  for n, c in ((RED, curses.COLOR_RED), (GREEN, curses.COLOR_GREEN),
               (CYAN, curses.COLOR_CYAN), (YELLOW, curses.COLOR_YELLOW)):
    curses.init_pair(n, c, -1)
  put(scr, 0, 0, "learning..."); scr.refresh(); ui = Ui(app)
  scr.timeout(30); dirty = True
  while True:
    if tick(ui) or dirty: draw(scr, ui)
    k = scr.getch(); dirty = k != -1
    if k == 27:                      # a sequence curses did not know:
      while scr.getch() != -1: pass  # drop all of it, not key by key
      continue
    if dirty:
      r = press(ui, k)
      if r == "quit": return
      if type(r) is tuple: r[1](ui, ask(scr, r[0]))
