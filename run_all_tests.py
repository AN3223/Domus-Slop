#!/usr/bin/env python3
"""Run the full Domus test suite sequentially (avoids CPU contention timeouts)."""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
GOLFED = os.path.join(HERE, 'domus.py')
REFERENCE = os.path.join(HERE, 'domus_reference.py')

# Each step: (label, command, interpreter under test). The interpreter is passed
# explicitly to every step so no stale DOMUS_INTERP value from the caller leaks in.
steps = [
    ('Interpreter tests (golfed domus.py)', [sys.executable, 'test_interpreter.py'], GOLFED),
    ('Interpreter tests (reference domus_reference.py)', [sys.executable, 'test_interpreter.py'], REFERENCE),
    ('Minifier equivalence tests', [sys.executable, 'tests/test_minify.py'], GOLFED),
    ('Conway Life differential + PTY tests', [sys.executable, 'tests/test_life.py', 'life.dm'], GOLFED),
    ('Snake differential + PTY tests', [sys.executable, 'tests/test_snake.py', 'snake.dm'], GOLFED),
    ('LZ77 compression round-trip tests', [sys.executable, 'tests/test_lz.py', 'lz.dm'], GOLFED),
]

t0 = time.time()
for name, cmd, interp in steps:
    print(f'=== {name} ===', flush=True)
    t = time.time()
    env = dict(os.environ, DOMUS_INTERP=interp)
    r = subprocess.run(cmd, env=env, timeout=900)
    if r.returncode != 0:
        print(f'FAILED: {name} (exit {r.returncode})', file=sys.stderr)
        sys.exit(r.returncode)
    print(f'    OK ({time.time() - t:.1f}s)\n', flush=True)

print(f'ALL DOMUS TEST SUITES PASSED in {time.time() - t0:.1f}s')
