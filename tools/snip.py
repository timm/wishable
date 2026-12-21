#!/usr/bin/env -S python3 -B
# snip.py : cut named functions (or classes, or `the =`) out of a python
# file, so the pamphlet includes code by name, never by line number.
#   snip.py FILE NAME...      the source of each NAME, in the order given
#   snip.py -n FILE NAME...   how many lines of code (no blanks, comments)
#   snip.py -at FILE NAME     FILE:LINE where NAME starts
import ast, os, sys

def where(file):
  "name -> (first line, last line), for every top-level def or assignment."
  out = {}
  for x in ast.parse(open(file).read()).body:
    first = min([x.lineno] + [d.lineno for d in
                              getattr(x, "decorator_list", [])])
    if isinstance(x, (ast.FunctionDef, ast.ClassDef)):
      out[x.name] = first, x.end_lineno
    elif isinstance(x, ast.Assign):
      for t in x.targets:
        if isinstance(t, ast.Name): out[t.id] = first, x.end_lineno
  return out

def code(file, names):
  lines, at = open(file).read().splitlines(), where(file)
  for n in names:
    if n not in at: sys.exit(f"snip.py: no {n} in {file}")
  return [lines[at[n][0] - 1:at[n][1]] for n in names]

def loc(chunks):
  return sum(1 for c in chunks for s in c
             if s.strip() and not s.strip().startswith("#"))

if __name__ == "__main__":
  a = sys.argv[1:]
  if a[0] == "-n": print(loc(code(a[1], a[2:])))
  elif a[0] == "-at":
    print(f"{os.path.basename(a[1])}:{where(a[1])[a[2]][0]}")
  else: print("\n\n".join("\n".join(c) for c in code(a[0], a[1:])))
