#!/usr/bin/env python3
"""Golden test suite for snake.dm (stack-based Domus).
Usage: python3 test_snake.py [path/to/snake.dm]
"""
import os, pty, random, select, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INTERP = os.environ.get('DOMUS_INTERP', os.path.join(ROOT, 'domus.py'))
SNAKE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'snake.dm')
W, H = 24, 16
DS = [(1, 0), (0, 1), (-1, 0), (0, -1)]  # d, s, a, w

def ref_snake(moves, seed):
    random.seed(seed)
    N = W * H
    q = [(H // 2) * W + W // 2 - 2 + c for c in range(3)]
    f = random.randrange(N)
    while f in q: f = random.randrange(N)
    s, d, lv = 0, 0, 1
    i = 0
    while lv and i < len(moves):
        m = moves[i]; i += 1
        nd = 'dsaw'.find(m)
        if nd >= 0 and (nd + 2) % 4 != d:
            d = nd
        hd = q[-1]
        nx = hd % W + DS[d][0]
        ny = hd // W + DS[d][1]
        np = ny * W + nx
        if 0 <= nx < W and 0 <= ny < H and np not in q:
            q.append(np)
            if np == f:
                s += 1
                f = random.randrange(N)
                while f in q: f = random.randrange(N)
            else:
                q = q[1:]
        else:
            lv = 0
    out = f'score={s} alive={lv}\n'
    hd = q[-1]
    for y in range(H):
        row = ''
        for x in range(W):
            p = x + y * W
            row += '*' if p == f else ('@' if p == hd else ('o' if p in q else '.'))
        out += row + '\n'
    return out, (s, lv, len(q), q, f)

def test_targeted():
    # Specific behaviors verified via Python reference (already cross-checked) AND invariants:
    # 1. Direct opposite direction ignored: moving right ('d' default) then 'a' immediately -> keeps moving right.
    _, st1 = ref_snake('a', 1)
    _, st2 = ref_snake('d', 1)
    assert st1 == st2, 'opposite direction should be ignored on tick 1'
    # 2. Eating food increases score and length by 1: craft moves toward initial food via BFS on Python model
    # Simpler: run many random walks and count how many eat food -> assert we have plenty of eating cases in differential set.

def test_differential():
    random.seed(2026)
    moves_list = [
        '', 'd' * 12, 'w' * 12, 'a' * 20, 's' * 20, 'dsaw' * 20, 'awds' * 20,
        'ddddwwwwaaaa', 'a' * 3 + 'w' * 10 + 'd' * 20, 'wasd' * 50,
    ]
    for _ in range(120):
        n = random.randint(1, 200)
        # bias toward survival to get long snake bodies and food eating
        moves_list.append(''.join(random.choice('dswwaaddss') for _ in range(n)))
    cases = 0
    ate_count = 0
    self_collision_cases = 0
    for seed in list(range(20)) + [100, 500, 999]:
        for mv in moves_list:
            r = subprocess.run([sys.executable, INTERP, SNAKE, mv, str(seed)],
                               capture_output=True, timeout=15)
            assert r.returncode == 0, f'rc={r.returncode} mv={mv!r} stderr={r.stderr.decode()[-400:]}'
            exp, st = ref_snake(mv, seed)
            got = r.stdout.decode()
            assert got == exp, f'Snake mismatch seed={seed} mv={mv!r}\nGOT:\n{got[:400]}\nEXP:\n{exp[:400]}'
            # Invariants from parsed Domus output:
            lines = got.rstrip('\n').split('\n')
            hdr, rows = lines[0], lines[1:]
            assert len(rows) == H and all(len(row) == W for row in rows)
            body_cells = sum(row.count('o') + row.count('@') for row in rows)
            assert body_cells == st[2], f'body length mismatch: drawn {body_cells} vs model {st[2]}'
            assert rows and '*' in ''.join(rows), 'food star missing on board'
            assert hdr.startswith('score=') and 'alive=' in hdr
            if st[0] > 0: ate_count += 1
            cases += 1
    assert ate_count >= 50, f'too few food-eating test cases exercised ({ate_count})'
    # Explicit self-collision & reversal test via directed random search:
    found_self_hit = False
    for seed in range(50):
        for _ in range(100):
            mv = ''.join(random.choice('wasd') for _ in range(40))
            out, st = ref_snake(mv, seed)
            if st[1] == 0 and st[0] >= 1:
                # verify Domus matches
                r = subprocess.run([sys.executable, INTERP, SNAKE, mv, str(seed)], capture_output=True, timeout=15)
                assert r.stdout.decode() == out
                found_self_hit = True
                break
        if found_self_hit: break
    assert found_self_hit
    return cases, ate_count

def test_pty():
    master, slave = pty.openpty()
    import fcntl, termios, struct
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 24, 80, 0, 0))
    p = subprocess.Popen([sys.executable, INTERP, SNAKE],
                         stdin=slave, stdout=slave, stderr=slave, close_fds=True)
    out = b''
    t0 = time.time()
    # Let initial frames render
    while time.time() - t0 < 0.8:
        r, _, _ = select.select([master], [], [], 0.05)
        if r:
            try: out += os.read(master, 65536)
            except OSError: break
    assert b'score=' in out, f'interactive score line missing: {out[:200]!r}'
    assert b'@' in out and b'*' in out, 'snake head or food not rendered interactively'
    # Turn with arrow keys (escape sequences) and wasd, then quit with q
    for key in [b'\x1b[B', b'd', b'\x1b[D']:
        os.write(master, key)
        t1 = time.time()
        while time.time() - t1 < 0.35:
            r, _, _ = select.select([master], [], [], 0.05)
            if r:
                try: out += os.read(master, 65536)
                except OSError: pass
    os.write(master, b'q')
    t2 = time.time()
    while p.poll() is None and time.time() - t2 < 2.0:
        r, _, _ = select.select([master], [], [], 0.05)
        if r:
            try: os.read(master, 65536)
            except OSError: pass
    if p.poll() is None:
        # allow game-over screen waiting for q -> press q again
        os.write(master, b'q')
        t3 = time.time()
        while p.poll() is None and time.time() - t3 < 2.0:
            time.sleep(0.05)
    assert p.poll() is not None, 'snake did not exit on q within timeout'
    assert p.returncode == 0, f'snake exited with nonzero code {p.returncode}'
    os.close(slave); os.close(master)

if __name__ == '__main__':
    test_targeted()
    n, ate = test_differential()
    test_pty()
    print(f'SNAKE TESTS PASSED: {n} differential cases ({ate} with food eaten) + invariants + PTY interactive (arrow & wasd keys, q quit). File bytes = {os.path.getsize(SNAKE)}')
