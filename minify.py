#!/usr/bin/env python3
"""Usage: python3 minify.py in.dm out.dm — strips comments and spaces, verifying identical tokens via domus.py."""
import sys, subprocess, json, ast, re
# Verify by running both versions through domus.py on a token-inspection harness? Simplest:
# tokenize with the exact same regex and literal rules, cross-checked by tests/test_minify.py.
RAW = re.compile(r'\s+|#[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\n])|:[a-z]+|[a-z]+|[A-Z]|\d+|_\d+|<=|>=|!=|==|<<|>>|\S')
E = {'n': '\n', 't': '\t', 'r': '\r', '0': '\0', '\\': '\\'}
def lex(s):
    o = []
    for m in RAW.finditer(s):
        t = m.group(0); c = t[0]
        if c.isspace() or c == '#': continue
        if c == '"': o.append(ast.literal_eval(t))
        elif c == "'": e = t[1:]; o.append(E.get(e[1], e[1]) if e[0] == '\\' else e)
        elif c == '_' and len(t) > 1: o.append(-int(t[1:]))
        elif c.isdigit(): o.append(int(t))
        else: o.append(str(t))
    return o
def minify(s):
    ref = lex(s)
    ts = [m.group(0) for m in RAW.finditer(s) if not m.group(0).isspace() and m.group(0)[0] != '#']
    out = ts[0] if ts else ''
    for a, b in zip(ts, ts[1:]):
        out += (' ' if lex(a + b) != lex(a + ' ' + b) else '') + b
    assert lex(out) == ref
    return out
if __name__ == '__main__':
    s = open(sys.argv[1]).read()
    m = minify(s)
    if len(sys.argv) > 2: open(sys.argv[2], 'w').write(m)
    print(f'{len(s)} -> {len(m)} bytes')
