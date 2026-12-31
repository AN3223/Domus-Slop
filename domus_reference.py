#!/usr/bin/env python3
"""Domus — stack-based golf language.
Usage: python3 domus.py prog.dm [args...] | python3 domus.py -e 'code' [args...]
"""
import ast, atexit, operator as O, os, random, re, select, sys, termios, time, tty

class C(list): pass
class F(list): pass
class V(str): pass
class Br(Exception): pass

TOK = re.compile(r'\s+|#[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\n])|:[a-z]+|[a-z]+|[A-Z]|\d+|_\d+|<=|>=|!=|==|<<|>>|\S')
ESC = {'n': '\n', 't': '\t', 'r': '\r', '0': '\0', '\\': '\\'}

def lex(s):
    out = []
    for m in TOK.finditer(s):
        t = m.group(0)
        c = t[0]
        if c.isspace() or c == '#': continue
        if c == '"': out.append(ast.literal_eval(t))
        elif c == "'":
            e = t[1:]
            out.append(ESC.get(e[1], e[1]) if e.startswith('\\') else e)
        elif c == '_' and len(t) > 1 and t[1].isdigit(): out.append(-int(t[1:]))
        elif c.isdigit(): out.append(int(t))
        else: out.append(V(t))
    return out

def parse(t, p=0):
    o = []
    while p < len(t):
        x = t[p]; p += 1
        if type(x) is V and x == '}': return C(o), p
        if type(x) is V and x == '{':
            b, p = parse(t, p); o.append(b)
        else: o.append(x)
    return C(o), p

S, D = [], [{}]
MK = object()
p = S.pop
u = S.append

def evb(b):
    ev(b[0] if type(b) is F else b)

def ex(v):
    if type(v) is C: ev(v)
    elif type(v) is F: callcl(v)
    else: u(v)

def callcl(v):
    saved = D[:]
    D[:] = list(v[1:]) + [{}]
    try: ev(v[0])
    finally: D[:] = saved

def ev(code):
    for t in code:
        ty = type(t)
        if ty is C or ty is F or ty is int or (ty is str and ty is not V):
            u(t)
        elif t == '[': u(MK)
        elif t == ']':
            a = []
            while S[-1] is not MK: a.append(p())
            p(); u(a[::-1])
        elif t == ':': u(S[-1])
        elif str(t).startswith(':'):
            k = str(t)[1:]
            v = p()
            for d in reversed(D):
                if k in d:
                    d[k] = v
                    break
            else:
                D[-1][k] = v
        else:
            for i in range(len(D) - 1, -1, -1):
                if t in D[i]:
                    v = D[i][t]
                    if type(v) is F: callcl(v)
                    elif type(v) is C:
                        cl = F([v]); cl.extend(D[:i + 1]); callcl(cl)
                    else: u(v)
                    break
            else:
                B[str(t)]()

if sys.stdin.isatty():
    _old = termios.tcgetattr(0)
    tty.setcbreak(0)
    atexit.register(termios.tcsetattr, 0, termios.TCSADRAIN, _old)

def key():
    if not select.select([0], [], [], 0)[0]: return ''
    c = os.read(0, 1).decode('latin-1')
    if c == '\x1b':
        seq = ''
        while select.select([0], [], [], 0.005)[0] and len(seq) < 6:
            seq += os.read(0, 1).decode('latin-1')
            if seq in ('[A', '[B', '[C', '[D'): break
        return {'[A': 'w', '[B': 's', '[C': 'd', '[D': 'a'}.get(seq, '')
    return c.lower()

def enc(s):
    if not isinstance(s, str): s = str(s)
    try: return s.encode('latin-1')
    except UnicodeEncodeError: return s.encode('utf-8')

def ws(d):
    sys.stdout.buffer.write(enc(d)); sys.stdout.buffer.flush()

def rd(path):
    data = sys.stdin.buffer.read() if path in ('', '-') else open(path, 'rb').read()
    return data.decode('latin-1')

def wr(path, data):
    if path in ('', '-'): ws(data)
    else:
        with open(path, 'wb') as f: f.write(enc(data))

def ar(f):
    def g():
        b = p(); a = p(); u(f(a, b))
    return g

def seqof(a):
    return range(a) if type(a) is int else a

def op_q():
    e = p(); t = p(); c = p()
    ex(t if c else e)

def op_w():
    b = p(); a = p()
    try:
        while True:
            evb(a)
            if not p(): break
            evb(b)
    except Br: pass

def op_t():
    b = p(); a = p()
    try:
        for x in seqof(a):
            u(x); evb(b)
    except Br: pass

def op_m():
    b = p(); a = p()
    r = []
    for x in seqof(a):
        u(x)
        try: evb(b)
        except Br: break
        r.append(p())
    u(r)

def op_idx():
    b = p(); a = p()
    u(a.get(b, 0) if type(a) is dict else a[b])

def op_sl():
    z = p(); y = p(); x = p()
    u(x[y:y + z] if z >= 0 else x[y:])

def op_put():
    v = p(); i = p(); l = p()
    l[i] = v
    u(l)

def op_app():
    v = p(); l = p()
    l.append(v)
    u(l)

def op_b():
    o = p()
    if type(o) is str: u([ord(c) for c in o])
    else: u(''.join(chr(v) if type(v) is int else v for v in o))

def op_f():
    b = p(); a = p()
    if type(a) is list:
        try: u(a.index(b))
        except ValueError: u(-1)
    else: u(a.find(b))

def op_ff():
    z = p(); b = p(); a = p()
    u(a.find(b, z))

B = {
    '+': ar(lambda a, b: a + b), '-': ar(lambda a, b: a - b),
    '*': ar(lambda a, b: b.join(a) if type(a) is list and type(b) is str else a * b),
    '/': ar(lambda a, b: a.split(b) if type(a) is str and type(b) is str else a // b),
    '%': ar(lambda a, b: a % b),
    '&': ar(lambda a, b: a & b), '|': ar(lambda a, b: a | b), '^': ar(lambda a, b: a ^ b),
    '=': ar(lambda a, b: int(a == b)), '<': ar(lambda a, b: int(a < b)), '>': ar(lambda a, b: int(a > b)),
    '<=': ar(lambda a, b: int(a <= b)), '>=': ar(lambda a, b: int(a >= b)), '!=': ar(lambda a, b: int(a != b)),
    '<<': ar(lambda a, b: a << b), '>>': ar(lambda a, b: a >> b),
    '!': lambda: u(int(not p())),
    '~': lambda: (lambda v: evb(v) if type(v) in (C, F) else u(~v))(p()),
    '?': op_q,
    'W': op_w, 'T': op_t, 'M': op_m, '.': op_idx, ',': op_sl,
    ';': lambda: p(), '\\': lambda: S.insert(len(S) - 2, p()), '$': lambda: u(S[-2]),
    '(': lambda: u(p() - 1), ')': lambda: u(p() + 1),
    '`': lambda: (_ for _ in ()).throw(Br()),
    '@': lambda: (lambda d: wr(p(), d))(p()),  # stack: path data @ -> pops data first (top), then path

    'A': op_app, 'B': op_b, 'C': lambda: u(chr(p())), 'D': lambda: u(random.randrange(p())),
    'E': lambda: u(min(p(), p())), 'F': op_f, '==': op_ff, 'G': lambda: ws('\x1b[H\x1b[2J'),
    'H': lambda: u(rd(p())), 'I': lambda: u(int(p())),
    'J': lambda: u(max(p(), p())), 'K': lambda: u(key()), 'L': lambda: u(len(p())),
    'N': lambda: u({}), 'O': lambda: u(ord(p())), 'P': op_put,
    'Q': lambda: sys.exit(0), 'R': lambda: u(list(range(p()))),
    'S': lambda: u(str(p())), 'U': lambda: print(p(), flush=True), 'V': lambda: ws(p()),
    'X': lambda: random.seed(p()), 'Y': lambda: u(sum(p())), 'Z': lambda: time.sleep(p() / 1000),
}

def main():
    av = sys.argv[1:]
    if not av:
        print(__doc__); return
    src, rest = (av[1], av[2:]) if av[0] == '-e' else (open(av[0]).read(), av[1:])
    D[0]['args'] = rest
    sys.setrecursionlimit(20000)
    try: ev(parse(lex(src))[0])
    except Br: pass

if __name__ == '__main__':
    main()
