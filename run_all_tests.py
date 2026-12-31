#!/usr/bin/env python3
"""Run the full Domus test suite sequentially (avoids CPU contention timeouts)."""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
env = dict(os.environ, DOMUS_INTERP=os.path.join(HERE, 'domus.py'))

steps = [
    ('Interpreter unit + PTY tests', [sys.executable, 'test_interpreter.py']),
    ('Minifier equivalence tests', [sys.executable, 'tests/test_minify.py']),
    ('Conway Life differential + PTY tests', [sys.executable, 'tests/test_life.py', 'life.dm']),
    ('Snake differential + PTY tests', [sys.executable, 'tests/test_snake.py', 'snake.dm']),
    ('LZ77 compression round-trip tests', [sys.executable, 'tests/test_lz.py', 'lz.dm']),
]

t0 = time.time()
for name, cmd in steps:
    print(f'=== {name} ===', flush=True)
    t = time.time()
    r = subprocess.run(cmd, env=env, timeout=900)
    if r.returncode != 0:
        print(f'FAILED: {name} (exit {r.returncode})', file=sys.stderr)
        sys.exit(r.returncode)
    print(f'    OK ({time.time() - t:.1f}s)\n', flush=True)

print(f'ALL DOMUS TEST SUITES PASSED in {time.time() - t0:.1f}s')
