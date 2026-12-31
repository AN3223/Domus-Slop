#!/usr/bin/env python3
"""Golden test suite for life.dm (stack-based Domus).
Usage: python3 test_life.py [path/to/life.dm]
"""
import os, pty, random, select, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INTERP = os.environ.get('DOMUS_INTERP', os.path.join(ROOT, 'domus.py'))
LIFE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'life.dm')
W, H = 20, 16

def ref_life_grid(gr, gens):
    gr = gr[:]
    for _ in range(gens):
        ng = []
        for i in range(W * H):
            x, y = i % W, i // W
            c = sum(gr[((y + dy) % H) * W + ((x + dx) % W)]
                    for dy in (-1, 0, 1) for dx in (-1, 0, 1)) - gr[i]
            ng.append(1 if c == 3 or (c == 2 and gr[i]) else 0)
        gr = ng
    return gr

def fmt(gr):
    return '\n'.join(''.join('#' if v else '.' for v in gr[y * W:(y + 1) * W]) for y in range(H))

def domus_init(seed):
    random.seed(seed)
    return [random.randrange(2) for _ in range(W * H)]

def test_headless():
    cases = 0
    for seed in list(range(30)) + [12345, 99999, 2**20 + 7]:
        for gens in [0, 1, 2, 3, 5, 10, 25, 60]:
            r = subprocess.run([sys.executable, INTERP, LIFE, str(gens), str(seed)],
                               capture_output=True, timeout=15)
            exp = fmt(ref_life_grid(domus_init(seed), gens))
            assert r.returncode == 0, f'rc={r.returncode} stderr={r.stderr.decode()[-500:]}'
            assert r.stdout.decode() == exp, (
                f'Life mismatch seed={seed} gens={gens}\nGOT:\n{r.stdout.decode()}\nEXP:\n{exp}')
            cases += 1
    # Determinism: same args twice -> identical output
    r1 = subprocess.run([sys.executable, INTERP, LIFE, '15', '777'], capture_output=True)
    r2 = subprocess.run([sys.executable, INTERP, LIFE, '15', '777'], capture_output=True)
    assert r1.stdout == r2.stdout and len(r1.stdout) > 100
    # Known Life patterns via interpreter-internal check? Verify standard Life rules directly on
    # blinker and block inside our reference model (validates ref model itself):
    bl = [0] * (W * H)
    for x in (8, 9, 10): bl[5 * W + x] = 1
    assert ref_life_grid(bl, 2) == bl
    return cases

def test_pty():
    master, slave = pty.openpty()
    import fcntl, termios, struct
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 24, 80, 0, 0))
    p = subprocess.Popen([sys.executable, INTERP, LIFE],
                         stdin=slave, stdout=slave, stderr=slave, close_fds=True)
    out = b''
    t0 = time.time()
    # Collect several animation frames
    while time.time() - t0 < 2.0:
        r, _, _ = select.select([master], [], [], 0.1)
        if r:
            try: out += os.read(master, 65536)
            except OSError: break
    # Clear screen sequence appears in animation
    assert b'\x1b[H\x1b[2J' in out, f'no terminal clear in interactive output: {out[:200]!r}'
    assert b'#' in out, 'no live cells rendered'
    # Press q -> clean exit within 2 seconds
    os.write(master, b'q')
    t1 = time.time()
    while p.poll() is None and time.time() - t1 < 2.0:
        r, _, _ = select.select([master], [], [], 0.05)
        if r:
            try: os.read(master, 65536)
            except OSError: pass
    assert p.poll() is not None, 'life did not exit on q within 2s'
    assert p.returncode == 0, f'nonzero exit code on q: {p.returncode}'
    os.close(slave); os.close(master)

if __name__ == '__main__':
    n = test_headless()
    test_pty()
    print(f'LIFE TESTS PASSED: {n} differential cases + determinism + PTY interactive (render, q quit, exit 0). File bytes = {os.path.getsize(LIFE)}')
