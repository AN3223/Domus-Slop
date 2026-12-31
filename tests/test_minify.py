#!/usr/bin/env python3
"""Verify minify.py preserves exact token streams and runtime behavior on all sources + tricky literals."""
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minify import minify, lex

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INTERP = os.path.join(ROOT, 'domus.py')

sources = [
    '1 2 + U',
    'x y :x :y y x - U',
    ':x 5 U x',          # :x assignment vs : dup + x variable
    '0 >= <= != == << >> + - * / % & | ^ ! ~ ?',
    '"a{b}#c\\n\\\"d\\\\" U',
    "'\\n O U '\\t O U '\\0 O U 'A O U",
    '# comment with { } :x "unclosed\n42 U',
    '1 1280 << ( :m m 1 80 << ( / U',
    'args ["-""-"] + :a a U',
]
for src in sources:
    m = minify(src)
    assert lex(m) == lex(src), (src, m)
    a = subprocess.run([sys.executable, INTERP, '-e', src], capture_output=True)
    b = subprocess.run([sys.executable, INTERP, '-e', m], capture_output=True)
    assert a.returncode == b.returncode and a.stdout == b.stdout, (src, m, a.stdout, b.stdout)

# Also verify the shipped golfed programs re-minify to byte-identical files from src/
for name in ('life.dm', 'snake.dm', 'lz.dm'):
    src_p = os.path.join(ROOT, 'src', name)
    dst_p = os.path.join(ROOT, name)
    m = minify(open(src_p).read())
    actual = open(dst_p).read()
    assert m == actual, f'{name}: minified src ({len(m)} B) != shipped {name} ({len(actual)} B)'

print(f'MINIFY TESTS PASSED ({len(sources)} tricky snippets + 3 exact src->minified reproductions)')
