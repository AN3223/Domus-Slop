#!/usr/bin/env python3
"""Exhaustive test suite for the stack-based Domus interpreter."""
import os, pty, select, subprocess, sys, tempfile, time, termios, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
INTERP = os.environ.get('DOMUS_INTERP', os.path.join(HERE, 'domus.py'))

def run(src, *args, stdin=b''):
    with tempfile.NamedTemporaryFile('w', suffix='.dm', delete=False) as f:
        f.write(src)
        path = f.name
    try:
        r = subprocess.run([sys.executable, INTERP, path, *args],
                           input=stdin, capture_output=True, timeout=10)
    finally:
        os.unlink(path)
    return r.returncode, r.stdout, r.stderr

CASES = [
    ('add', '1 2+U', '3\n'),
    ('sub', '10 3-U', '7\n'),
    ('mul', '6 7*U', '42\n'),
    ('floordiv_neg', '_7 2/U', '-4\n'),
    ('mod', '17 5%U', '2\n'),
    ('shiftl', '1 10<<U', '1024\n'),
    ('shiftr', '256 4>>U', '16\n'),
    ('bitand_or_xor', '5 3&U 5 2|U 5 1^U', '1\n7\n4\n'),
    ('eq', '3 3=U 3 4=U', '1\n0\n'),
    ('neq', '3 4!=U', '1\n'),
    ('cmp_ops', '2 3<U 3 2<U 2 2<=U 2 2>=U 2 3>U', '1\n0\n1\n1\n0\n'),
    ('logical_not', '0!U 5!U', '1\n0\n'),
    ('bitwise_not', '0 ~ U', '-1\n'),
    ('neg_literals', '_5_3+U', '-8\n'),
    ('dup', '5 : U U', '5\n5\n'),
    ('drop', '5 6 ; U', '5\n'),
    ('swap', '1 2 \\ U U', '1\n2\n'),
    ('over', '1 2 $ U U U', '1\n2\n1\n'),
    ('inc_dec', '5 ( U 5 ) U', '4\n6\n'),
    ('char_lits', "'A O U '\\n O U '\\t O U '\\0 O U", '65\n10\n9\n0\n'),
    ('chr_ord', '65 C U 65 C O U', 'A\n65\n'),
    ('int_str', '"123" I U _45 I U 456 S U', '123\n-45\n456\n'),
    ('str_concat', '"foo" "bar" + U', 'foobar\n'),
    ('str_repeat', '"ab" 3 * U', 'ababab\n'),
    ('list_repeat', '[1 2] 2 * U', '[1, 2, 1, 2]\n'),
    ('join', '["a" "b" "c"] "-" * U', 'a-b-c\n'),
    ('split', '"a,b,c" "," / U', "['a', 'b', 'c']\n"),
    ('list_lit', '[1 2 3] U [] U', '[1, 2, 3]\n[]\n'),
    ('list_index', '[10 20 30] 1 . U [10 20 30] _1 . U', '20\n30\n'),
    ('str_index', '"hello" 1 . U "hello" _1 . U', 'e\no\n'),
    ('slice_len', '"abcdef" 1 3 , U [0 1 2 3 4] 2 2 , U', 'bcd\n[2, 3]\n'),
    ('slice_to_end', '"abcdef" 2 _1 , U', 'cdef\n'),
    ('list_put', '[10 20] 0 99 P U', '[99, 20]\n'),
    ('list_append', '[10] 20 A 30 A U', '[10, 20, 30]\n'),
    ('dict_empty', 'N U', '{}\n'),
    ('dict_ops', 'N "k" 42 P :d d "k" . U d "missing" . U', '42\n0\n'),
    ('dict_missing', 'N "a" 7 P :m m "b" . U', '0\n'),
    ('length', '"hello" L U [1 2 3] L U N L U', '5\n3\n0\n'),
    ('sum_list', '[1 2 3 4] Y U', '10\n'),
    ('min_max', '3 7 E U 3 7 J U', '3\n7\n'),
    ('find_string', '"hello" "ll" F U "hello" "z" F U', '2\n-1\n'),
    ('find_list', '[5 6 7] 6 F U [5 6 7] 9 F U', '1\n-1\n'),
    ('str_to_bytes', '"ABC" B U', '[65, 66, 67]\n'),
    ('bytes_to_str', '[65 66 67] B U', 'ABC\n'),
    ('bytes_roundtrip', '"a\\x00b" B B "a\\x00b" = U', '1\n'),
    ('ternary_values', '1 10 20 ? U 0 10 20 ? U', '10\n20\n'),
    ('ternary_blocks', '1 { 5 } { 6 } ? U 0 { 5 } { 6 } ? U', '5\n6\n'),
    ('ternary_nested_values', '1 2 0 4 5 ? ? U', '2\n'),
    ('if_then_only', '1 { "yes" U } {} ? 0 { "no" U } {} ?', 'yes\n'),
    ('if_scope_shared', '3 { 7 :z } {} ? z U', '7\n'),
    ('while_loop', '0 { : 10 < } { 1 + } W U', '10\n'),
    ('for_range_sum', '0 5 { + } T U', '10\n'),
    ('for_string_concat', '"" "abc" { + } T U', 'abc\n'),
    ('break_word_for', '0 10 { ` 99 } T U', '0\n'),
    ('break_word_while', '0 { 1 } { 1 + ` } W U', '1\n'),
    ('map_on_int', '5 { 2 * } M U', '[0, 2, 4, 6, 8]\n'),
    ('map_on_list', '[1 2 3] { 10 * } M U', '[10, 20, 30]\n'),
    ('map_on_str', '"abc" { O } M U', '[97, 98, 99]\n'),
    ('named_fn', '{ 2 * } :dbl 7 dbl U', '14\n'),
    ('recursion_fact', '{ :n n 1 > { n n 1 - f * } { 1 } ? } :f 5 f U', '120\n'),
    ('fib', '{ :n n 2 < { n } { n 1 - f n 2 - f + } ? } :f 12 f U', '144\n'),
    ('nonlocal_assign', '5 :x { x 1 + :x } :inc inc x U', '6\n'),
    ('nonlocal_update_existing', '99 :loc { 42 :loc loc U } :f f loc U', '42\n42\n'),
    ('local_tmp_is_local', '99 :loc { 42 :loc loc U } :f f loc U', '42\n42\n'),
    ('lexical_global_visible_in_fn', '7 :x { x U } :h { 99 :t h } :f f', '7\n'),
    ('range_list', '5 R U', '[0, 1, 2, 3, 4]\n'),
    ('exit_code', 'Q', ''),
    ('string_with_braces_and_hash', '"a{b}#c" L U', '6\n'),
    ('comments_ignored', '# :x 999 { unclosed\n1 # inline\n 2 + U', '3\n'),
    ('tilde_exec_block', '3 { 4 + } ~ U', '7\n'),

    # --- Real scoping model: named local blocks, dynamic body execution, upward assignment ---
    # Named local block called while its enclosing frame is active: sees the outer local.
    ('named_local_block_active_frame', '{ 10 :y { y U } :inner inner } :outer outer', '10\n'),
    # Called from a deeper nested function: the whole active chain (not a captured scope) is visible.
    ('named_local_block_deeper_frame', '{ 10 :y { y U } :inner { inner } :mid mid } :outer outer', '10\n'),
    # Nearest binding on the chain wins: an intermediate frame can shadow an outer local.
    ('named_local_block_shadowed', '{ 10 :y { y U } :inner { 20 :y inner } :mid mid } :outer outer', '20\n'),
    # Blocks retrieved from a collection are values; ~ executes them in the CURRENT chain.
    ('tilde_inline_block_updates_var', '1 :x { 2 :x } ~ x U', '2\n'),
    ('tilde_in_ternary_body_sees_local', '{ 7 :x 1 { x U } {} ? } :f f', '7\n'),
    ('tilde_in_T_body_sees_local', '{ 10 :k [1 2] { k + } T U } :f f', '12\n'),
    ('tilde_block_in_list_uses_local', '{ [ { x U } ] :blocks 7 :x blocks 0 . ~ } :f 99 :x f', '7\n'),
    ('tilde_block_in_list_uses_global', '[ { x U } ] :blocks 99 :x blocks 0 . ~', '99\n'),
    # Upward assignment: :w finds the existing global instead of creating a local.
    ('upward_assign_updates_global', '20 :w { 99 :w } :f f w U', '99\n'),
    ('upward_assign_through_two_frames', '{ 30 :z { 99 :z } :inner inner } :outer 1 :z outer z U', '99\n'),

    # --- Functions as values / higher-order idioms ---
    ('block_wrapper_for_named_fn', '{ 2 * } :dbl [1 2 3 4] { dbl } M U', '[2, 4, 6, 8]\n'),
    ('list_block_retrieve_tilde', '10 [ {2*} {5+} ] 1 . ~ U', '15\n'),
    ('dict_block_retrieve_tilde', 'N "k" { 3 * } P :d 7 d "k" . ~ U', '21\n'),
    ('higher_order_apply', '{ ~ } :apply 21 { 2 * } apply U', '42\n'),
    ('higher_order_map', '{ M } :maphof [1 2 3 4] { 10 + } maphof U', '[11, 12, 13, 14]\n'),
    # Block passed on stack and run via M sees callee's active scope (callee local y=100).
    ('stack_block_in_hof_M_uses_callee_scope', '{ 100 :y M } :app { [1 2 3] { y + } app } :caller caller U', '[101, 102, 103]\n'),

    # --- Functional idioms: fold/filter/composition/lazy branch/recursion ---
    ('fold_sum_list', '0 [1 2 3 4 5] { + } T U', '15\n'),
    ('fold_product_list', '1 [1 2 3 4 5] { * } T U', '120\n'),
    ('pure_filter_even', '[] [1 2 3 4 5 6] { :v v 2 % ! { [v] } { [] } ? + } T U', '[2, 4, 6]\n'),
    ('function_composition', '{ 2 * } :f { 3 + } :g { f g } :comp 5 comp U', '13\n'),
    ('lazy_branch_skips_divzero', '1 { 42 } { 1 0 / } ? U', '42\n'),
    ('factorial_six', '{ :n n 1 > { n n 1 - f * } { 1 } ? } :f 6 f U', '720\n'),
    ('mutual_recursion_even_odd', '{ :n n 0 = { 1 } { n 1 - odd } ? } :even { :n n 0 = { 0 } { n 1 - even } ? } :odd 10 even U', '1\n'),
]

for item in CASES:
    name, src, exp = item
    rc, out, err = run(src)
    assert rc == 0 and out.decode('latin-1') == exp, (
        f'FAIL {name}: rc={rc} got={out!r} expected={exp!r}\n{err.decode()[-800:]}')

# CLI args
rc, out, err = run('args 0 . U args 1 . U args L U', 'hello', 'world')
assert rc == 0 and out == b'hello\nworld\n2\n', (out, err)

# Binary stdin
rc, out, err = run('"-" H V', stdin=b'abc\x00\xff\n')
assert rc == 0 and out == b'abc\x00\xff\n', (out, err)

# Binary file read/write roundtrip for all 256 byte values:
with tempfile.TemporaryDirectory() as td:
    p1 = os.path.join(td, 'bin.dat')
    src = ('"" :s 0 :i { i 256 < } { s i C + :s i ) :i } W '
           f'"{p1}" s @ "{p1}" H L U "{p1}" H 255 . O U "{p1}" H 0 . O U')
    rc, out, err = run(src)
    assert rc == 0 and out == b'256\n255\n0\n', (out, err)
    assert open(p1, 'rb').read() == bytes(range(256))

# Negative scoping cases: blocks are NOT closures. A named block found in a global
# variable is called with only the global scope on its chain, and ~ bodies execute in
# the current chain -- so an escaped local block cannot see its defining frame's locals.
NEGATIVE_CASES = [
    # Existing lexical-chain-isolation case: global helper cannot see f's temporary local.
    ('global_helper_sees_no_caller_local', '{ t U } :h { 99 :t h } :f f', b'KeyError'),
    # (c) A top-level named function cannot see its caller's local variable.
    ('global_fn_sees_no_caller_local', '{ y U } :f { 10 :y f } :app app', b'KeyError'),
    # (d) Local block stored into a PRE-EXISTING global binding (index 0), called while
    # the defining frame is still active: D[:1] excludes that frame.
    ('escaped_block_global_slot_while_active', '0 :inner { 10 :y { y U } :inner inner } :outer outer', b"KeyError"),
    # ... and called after the defining frame has returned.
    ('escaped_block_global_slot_after_return', '0 :inner { 10 :y { y U } :inner } :outer outer inner', b"KeyError"),
    # A block passed on the stack into a global higher-order function that runs M
    # loses the caller's local: maphof runs with chain [global, maphof_local] and M
    # executes the body via evb in that chain, where caller-local y is absent.
    ('stack_block_in_global_M_loses_local', '{ M } :maphof { 10 :y [1 2 3] { y + } maphof U } :caller caller', b'KeyError'),
    # A brand-new name created by : inside a function lives only in that call's frame.
    ('new_local_invisible_at_global', '{ 5 :brandnew } :f f brandnew U', b'KeyError'),
    # Same, one frame deeper: the local is scoped to the inner call.
    ('new_nested_local_invisible_at_global', '{ { 5 :nestednew } :inner inner } :f f nestednew U', b'KeyError'),
    # (g) Lookup of a block bound to a name auto-executes it: dbl is consumed as a
    # unary function, leaving too few operands for M.
    ('named_block_autocall_breaks_M', '{ 2 * } :dbl [1 2 3 4] dbl M U', b'IndexError'),
]

for name, src, exc in NEGATIVE_CASES:
    rc, out, err = run(src)
    assert rc != 0 and exc in err, (
        f'FAIL {name}: rc={rc} out={out!r} expected {exc!r} on stderr\n{err.decode()[-800:]}')

# Optional parity guard: when testing the reference interpreter, confirm the core
# scoping snippets behave identically on the golfed interpreter (rc, stdout, and
# exception type on stderr), without duplicating the whole suite.
if os.path.basename(INTERP) != 'domus.py':
    golfed = os.path.join(HERE, 'domus.py')
    parity_snippets = [
        src for label, src, _ in CASES
        if 'block' in label or 'tilde' in label or 'assign' in label
    ] + [src for _, src, _ in NEGATIVE_CASES]
    for src in parity_snippets:
        a = subprocess.run([sys.executable, golfed, '-e', src],
                           capture_output=True, timeout=10)
        b = subprocess.run([sys.executable, INTERP, '-e', src],
                           capture_output=True, timeout=10)
        exc_a = a.stderr.splitlines()[-1].split(b':')[0] if a.stderr else b''
        exc_b = b.stderr.splitlines()[-1].split(b':')[0] if b.stderr else b''
        assert (a.returncode, a.stdout, exc_a) == (b.returncode, b.stdout, exc_b), (
            f'parity FAIL for {src!r}: golfed={(a.returncode, a.stdout, exc_a)!r} '
            f'reference={(b.returncode, b.stdout, exc_b)!r}')

# PTY interactive test: cbreak mode set on startup and restored on exit, non-blocking key(), arrow mapping
def pty_test():
    # Prints first non-empty key's char code via O, then Q exits; loops using W until K returns non-empty:
    src = '{ K :k k "" = } { 20 Z } W k O U Q'
    master, slave = pty.openpty()
    p = subprocess.Popen([sys.executable, INTERP, '-e', src],
                         stdin=slave, stdout=slave, stderr=slave, close_fds=True)
    # Wait until ICANON turns off (child entered cbreak mode):
    t0 = time.time()
    during = None
    while time.time() - t0 < 3:
        during = termios.tcgetattr(slave)
        if not (during[3] & termios.ICANON):
            break
        time.sleep(0.02)
    assert not (during[3] & termios.ICANON), 'ICANON should be off during execution'
    os.write(master, b'\x1b[A')  # up arrow -> K maps to 'w' -> O gives 119
    out = b''
    t0 = time.time()
    while time.time() - t0 < 5:
        r, _, _ = select.select([master], [], [], 0.05)
        if r:
            try: out += os.read(master, 4096)
            except OSError: break
        if p.poll() is not None:
            break
    rc = p.wait(timeout=3)
    after = termios.tcgetattr(slave)
    os.close(slave); os.close(master)
    assert rc == 0, (rc, out)
    assert after[3] & termios.ICANON, 'ICANON should be restored after exit'
    text = out.decode('latin-1', 'replace').replace('\r\n', '\n').strip()
    assert text == '119', f'expected 119 (ord of w from up arrow, no key echo), got {text!r}'

pty_test()
print(f'ALL INTERPRETER TESTS PASSED ({len(CASES)} core cases + scoping/dynamic-block semantics + '
      f'functional idioms + binary I/O + PTY termios/arrows) '
      f'[interpreter: {os.path.basename(INTERP)}]')
