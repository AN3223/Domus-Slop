#!/usr/bin/env python3
"""Golden test suite for lz.dm (stack-based Domus lossless compression).
Usage: python3 test_lz.py [path/to/lz.dm]
"""
import glob, os, random, subprocess, sys, tempfile, time, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INTERP = os.environ.get('DOMUS_INTERP', os.path.join(ROOT, 'domus.py'))
LZ = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'lz.dm')

def cli(mode, data, via_stdin=False):
    with tempfile.TemporaryDirectory() as td:
        pin, pz, pout = (os.path.join(td, n) for n in ('in.bin', 'c.z', 'out.bin'))
        t0 = time.time()
        if via_stdin:
            # Stdin/stdout mode: `lz.dm c` (1 arg) or `lz.dm c -` (2 args)
            r1 = subprocess.run([sys.executable, INTERP, LZ, mode, '-'],
                                input=data, capture_output=True, timeout=120)
            assert r1.returncode == 0, f'compress stdin failed: {r1.stderr.decode()[-500:]}'
            comp = r1.stdout
            r2 = subprocess.run([sys.executable, INTERP, LZ, 'd' if mode == 'c' else 'c', '-'],
                                input=comp, capture_output=True, timeout=120)
            assert r2.returncode == 0, f'decompress stdin failed: {r2.stderr.decode()[-500:]}'
            return r2.stdout, len(comp), time.time() - t0
        else:
            open(pin, 'wb').write(data)
            r1 = subprocess.run([sys.executable, INTERP, LZ, mode, pin, pz],
                                capture_output=True, timeout=120)
            assert r1.returncode == 0, f'compress failed: {r1.stderr.decode()[-500:]}'
            comp = open(pz, 'rb').read()
            r2 = subprocess.run([sys.executable, INTERP, LZ, 'd' if mode == 'c' else 'c', pz, pout],
                                capture_output=True, timeout=120)
            assert r2.returncode == 0, f'decompress failed: {r2.stderr.decode()[-500:]}'
            out = open(pout, 'rb').read()
            return out, len(comp), time.time() - t0

def corpus():
    rng = random.Random(424242)
    cases = [
        ('empty', b''),
        ('1byte_A', b'A'),
        ('1byte_nul', b'\x00'),
        ('1byte_ff', b'\xff'),
        ('2bytes', b'\x00\xff'),
        ('3bytes_same', b'aaa'),
        ('all_256_seq', bytes(range(256))),
        ('all_256_rev', bytes(range(255, -1, -1))),
        ('kwkwk', b'TOBEORNOTTOBEORTOBEORNOT' * 50),
        ('zeros_100k', b'\x00' * 100000),
        ('ones_byte_100k', b'\xff' * 100000),
        ('ab_100k', b'ab' * 50000),
        ('alpha_100k', (b'abcdefghijklmnopqrstuvwxyz' * 4000)[:100000]),
        ('nl_ending', b'line one\nline two\n'),
        ('trailing_nul', b'hello world\x00\x00'),
        ('long_runs_65k', b'a' * 65535 + b'b' * 65536 + b'c' * 65537),
        ('dict_reset_text', (open(os.path.join(ROOT, 'LANGUAGE.md'), 'rb').read() * 6)),
    ]
    # Python stdlib source files (real code compression)
    for f in ['/usr/local/lib/python3.12/random.py', '/usr/local/lib/python3.12/re/_compiler.py', INTERP]:
        if os.path.exists(f):
            cases.append((os.path.basename(f), open(f, 'rb').read()))
    # Random binary sizes including dictionary reset thresholds
    for n in [5, 10, 100, 1000, 5000, 20000, 65535, 65536, 65537]:
        cases.append((f'rand_{n}', rng.randbytes(n)))
    for s in range(30):
        n = rng.choice([0, 1, 2, 3, 7, 15, 16, 17, 255, 256, 257, 511, 4095, 4096, 4097, 12000])
        cases.append((f'fuzz_{s}_{n}', rng.randbytes(n)))
    # Semi-compressible mixed text + binary
    words = [b'the', b'quick', b'brown', b'fox', b'jumps', b'over', b'lazy', b'dog', b'lambda', b'stack']
    txt = b' '.join(rng.choice(words) for _ in range(15000)) + rng.randbytes(5000)
    cases.append(('mixed_text_bin', txt))
    return cases

if __name__ == '__main__':
    cases = corpus()
    passed = 0
    ratios = []
    max_expand = 0
    worst_rt_time = 0
    for name, data in cases:
        out, clen, t = cli('c', data)
        assert out == data, f'ROUNDTRIP FAILED for {name}: orig={len(data)} comp={clen} out={len(out)}'
        passed += 1
        worst_rt_time = max(worst_rt_time, t)
        if name in ('rand_20000', 'rand_65536', 'rand_65535'):
            expand = clen / max(1, len(data))
            max_expand = max(max_expand, expand)
            assert expand < 1.05, f'excessive expansion on random data: {expand:.3f} ({name})'
        z = len(zlib.compress(data, 1))
        ratios.append((name, len(data), clen, z))

    # Stdin/stdout pipeline tests:
    for payload in [b'', b'x', b'TOBEORNOTTOBEORNOT' * 30, bytes(range(256)) * 3, random.Random(7).randbytes(20000)]:
        out, _, _ = cli('c', payload, via_stdin=True)
        assert out == payload, f'stdin/stdout roundtrip failed for len={len(payload)}'

    print(f'LZ TESTS PASSED: {passed} file round-trips + 5 stdin/stdout pipe round-trips. File bytes = {os.path.getsize(LZ)}')
    print(f'Max compression expansion on incompressible random: {max_expand:.3f}x; slowest roundtrip: {worst_rt_time:.2f}s')
    print(f'{"name":24s} {"orig":>8s} {"domus":>8s} {"zlib1":>8s} {"ratio":>7s} vs_zlib1')
    for name, o, c, z in sorted(ratios, key=lambda r: -r[1])[:12]:
        print(f'{name:24s} {o:8d} {c:8d} {z:8d} {o/max(1,c):6.2f}x {z/max(1,c):5.2f}x')
