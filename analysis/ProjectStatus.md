# Project Audit, Verified Test Status, and Remaining Issues

> **Purpose:** Record what we verified about the Domus codebase as it exists today, what has already been fixed in git, and which issues remain open — so findings do not get lost when earlier conversation context disappears.
> **Analyzed revision:** git commit `8f26ff4` (`8f26ff4f138485e3185d2bd0be78a9d16e09cbb7`) on branch `main`.

---

## 1. Git history baseline

| Commit | Hash | Contents |
|---|---|---|
| Initial baseline | `ae30c05` | Initial import of `domus_submission` into git (branch `main`, plus `.gitignore` for `__pycache__/` and `*.py[cod]`). At this point `life.dm` was 255 bytes, `LANGUAGE.md` claimed "true lexical closures", and `test_interpreter.py` had 70 positive cases in `CASES` (plus additional top-level checks). |
| Analysis-aligned fixes | `8f26ff4` | Corrected scoping/closures docs, expanded and dual-interpreter tests, added stack comments in `src/*.dm`, golfed `life.dm` from 255 to 253 bytes, updated `README.md` sizes and testing notes. |

---

## 2. Verified file sizes on disk (`wc -c`, commit `8f26ff4`)

Measured directly with `wc -c` in `/home/user/domus_submission`:

| File | Exact bytes | Notes |
|---|---:|---|
| `domus.py` (golfed interpreter) | **4,480** | Stdlib-only Python; has not been modified since baseline (`git diff ae30c05..HEAD -- domus.py` is empty). |
| `domus_reference.py` (un-golfed reference) | **6,867** | Readable reference; unmodified. |
| `minify.py` (verified whitespace minifier) | **1,439** | Unmodified. |
| `life.dm` | **253** | Regenerated from `src/life.dm` via `minify.py`; 1 line, no trailing newline, 19 spaces. |
| `snake.dm` | **441** | Unmodified (token stream also identical to `src/snake.dm`). |
| `lz.dm` | **335** | Unmodified. |
| **Total (interpreter + all 3 `.dm` programs)** | **5,509** | `4,480 + 253 + 441 + 335 = 5,509`. (`README.md` budget table matches.) |

---

## 3. Full regression suite results (commit `8f26ff4`)

Ran `python3 run_all_tests.py` sequentially (avoids CPU contention timeouts) after all `8f26ff4` edits were in place.

- **Exit code:** `0`
- **Total time:** **406.4 seconds**
- **Final line:** `ALL DOMUS TEST SUITES PASSED in 406.4s`

Per-suite verified output:

| Suite (as labeled in `run_all_tests.py`) | Verified result summary | Duration |
|---|---|---:|
| `Interpreter tests (golfed domus.py)` | `ALL INTERPRETER TESTS PASSED (93 core cases + scoping/dynamic-block semantics + functional idioms + binary I/O + PTY termios/arrows) [interpreter: domus.py]` | 3.7s |
| `Interpreter tests (reference domus_reference.py)` | Same pass summary with `[interpreter: domus_reference.py]` | 5.4s |
| `Minifier equivalence tests` | `MINIFY TESTS PASSED (9 tricky snippets + 3 exact src->minified reproductions)` | 0.7s |
| `Conway Life differential + PTY tests` | `LIFE TESTS PASSED: 264 differential cases + determinism + PTY interactive (render, q quit, exit 0). File bytes = 253` | 248.1s |
| `Snake differential + PTY tests` | `SNAKE TESTS PASSED: 2990 differential cases (129 with food eaten) + invariants + PTY interactive (arrow & wasd keys, q quit). File bytes = 441` | 107.9s |
| `LZ77 compression round-trip tests` | `LZ TESTS PASSED: 60 file round-trips + 5 stdin/stdout pipe round-trips. File bytes = 335`; max expansion on incompressible random input `1.004x` (~0.4%); slowest round-trip `5.58s` | 40.6s |

Notes on test coverage details:
- `test_interpreter.py` `CASES` list now contains **93** positive cases (up from **70** entries in the baseline `CASES` list — verified by parsing `git show ae30c05:test_interpreter.py`), plus CLI-args, binary stdin/file, and other checks outside `CASES`. It also runs **9 negative cases** in `NEGATIVE_CASES` (expecting `KeyError` or `IndexError`), a cross-interpreter parity check when testing `domus_reference.py`, and a PTY interactive test (termios cbreak set/restored, non-blocking `K`, arrow escape mapping).
- `test_interpreter.py` now respects the `DOMUS_INTERP` environment variable. `run_all_tests.py` explicitly sets `DOMUS_INTERP` per step so application/minifier suites always run against `domus.py` by default.
- `tests/test_life.py` prints `os.path.getsize(LIFE)` dynamically (it never hardcoded `255`, so the 253-byte update required no edit to `tests/test_life.py`).

Additional checks performed after `8f26ff4`:
- **All 32 fenced code blocks in `LANGUAGE.md`** were extracted and executed against **both** `domus.py` and `domus_reference.py` — all matched their documented `# ->` outputs or expected exception types (`KeyError`, `IndexError`, `TypeError`, `ZeroDivisionError`, `RecursionError`).
- Snippets in `analysis/Paradigm.md` and `analysis/Expressivity.md` were verified against both interpreters before writing.

---

## 4. Already FIXED (do not re-report these as open)

Earlier audit findings that have **already been resolved** in commits `ae30c05`..`8f26ff4`:

| Earlier finding | Resolution in `8f26ff4` |
|---|---|
| `LANGUAGE.md` claimed "true lexical closures" and updating outer variables after outer return | Removed and replaced with verified `callcl` vs `evb` scoping model, non-escaping local behavior, escaping `KeyError` cases, and `~` dynamic scope examples. |
| `README.md` claimed "Real lexical closures" | Replaced with "Lexically scoped named local functions, dynamically scoped code blocks, lists, dicts, and bignum arithmetic" and pointer to `LANGUAGE.md`. |
| `README.md` byte sizes and totals showed 255 B Life / 5,511 B total | Updated to 253 B Life and 5,509 B total (table, heading, repo tree). |
| `life.dm` had redundant `{ 42 }` block around default seed | Replaced `{ 42 }` with `42` in `src/life.dm`, regenerated `life.dm` (253 B). |
| `test_interpreter.py` ignored `DOMUS_INTERP` and had no tests for escaping closures or dynamic `~` scope | Honors `DOMUS_INTERP`; added positive and negative scoping tests and a parity check. |
| `run_all_tests.py` tested interpreter only on `domus.py` | Now runs interpreter tests against both `domus.py` and `domus_reference.py` and pins other suites to `domus.py`. |
| Readable `src/*.dm` lacked detailed stack-effect comments on tricky expressions | Added extensive verified stack-effect/live-value comments (stripped by `minify.py` so zero byte cost in `.dm` files). |
| `LANGUAGE.md` Examples section contained broken dict examples and `...` placeholders | Replaced with tested dict counter idioms (`{'a': 3, 'b': 1, 'c': 1}` and int-key variant); also fixed broken absolute-value example (`x 0 < { 0 x - } { x } ?`) and clarified `?` eager evaluation of plain branch expressions. |
| Misleading print label `+ lexical closure` in `test_interpreter.py` | Updated to `scoping/dynamic-block semantics + functional idioms ... [interpreter: <name>]`. |

---

## 5. Still OPEN — known issues and deferred items

### 5.1 Still open (simple fixes that were not in scope of `8f26ff4`)

These were identified during our analysis but **not** fixed yet (Sections 4 and 5 of our review plan were explicitly excluded from `8f26ff4`, and one doc nit remained).

1. **Silent unmatched `}` syntax acceptance (`domus.py` and `domus_reference.py`).**
   - Reproduced directly:
     ```bash
     python3 domus.py -e '1U } 2U'
     ```
     Output: `1`, exit code `0` (the `}` causes `P` to return early, silently dropping `2U`).
   - Cause: `P` returns `(C(o), p)` whenever it sees `}` without checking whether it is inside a nested block (`depth`/`top` flag missing); `ev` also ignores non-special `V('}')`? Actually `P` consumes `}` as terminator, so top-level `}` just ends parsing.
   - Fix scope: touches parser (`P`/`parse` in both interpreters, adding a few bytes to golfed `domus.py` and breaking the 4,480-byte budget number unless golfed away). Deferred because we intentionally made **zero interpreter changes**.

2. **README sliding-window size mismatch (`4095` vs `4050`).**
   - `README.md` line 72 currently reads: `- 4095-byte sliding window, match lengths 4–19 ...`
   - `src/lz.dm` uses `i 4050 - 0 J` (`max(0, i - 4050)` search start) — a **4050-byte** lower search bound (maximum allowed match distance `i - q` is at most 4050, as also commented in `src/lz.dm`).
   - One-line documentation fix in `README.md` (plus optional clarification that `4095` is not the exact bound enforced by `src/lz.dm`). Not changed in `8f26ff4` because `8f26ff4` focused on scoping and Life size and we only confirmed this text during `analysis/` writing.

3. **Incompressible random data expansion phrasing (`README.md` line ~78).**
   - README says incompressible random data "expands by at most ~0.4% (plus ≤1 byte for NUL escaping)".
   - Measured expansion on random data in tests was `1.004x` (max ~0.4% observed), but because random data can contain runs of zero bytes (`[0,0]` → 2 bytes per NUL, doubling random 1/256 occurrences of NULs), the strict worst-case expansion bound for arbitrary byte streams is bounded by 2× (all-zero bytes as literals are 2×, or matches when ≥4 zeros exist cap it lower), and typical random data has only rare isolated NULs. Better phrasing: "expands by *roughly* ~0.4% on typical random inputs in practice (empirically ≤ ~0.4–0.5% in fuzz tests), and never more than 2× in any pathological case" — exact worst-case bound should be stated carefully rather than as a guarantee of 0.4%.

4. **Noisy `RecursionError` traceback on deep recursion.**
   - Deep recursion exits non-zero with a full Python traceback ending in `RecursionError: maximum recursion depth exceeded` (documented now in `LANGUAGE.md`). Catching `RecursionError` cleanly at top level to print a concise stderr message and exit non-zero was deferred with interpreter changes.

5. **Unix/POSIX dependency for terminal features.**
   - `domus.py` imports `termios` and `tty` unconditionally at startup and calls `tty.setcbreak(0)` if `sys.stdin.isatty()`. On native Windows Python (no `termios`/`tty` modules), the interpreter fails to import. Non-TTY pipes and Unix terminals work fine. Portability caveat, by design.

6. **Optional interpreter builtins / ergonomics (deliberately deferred — cost bytes in `domus.py`):**
   - Dedicated `filter` and/or `reduce` builtins (idioms already documented and working via `M`/`T`).
   - Explicit local-only assignment operator (without changing existing `:x` upward-assignment semantics that programs rely on).
   - Non-executing variable fetch operator (existing `{ f }` wrapper and `.` + `~` collection lookup already provide this capability).

### 5.2 Still OPEN — larger architectural / paradigm limits (not bugs, deliberate trade-offs or major work)

1. **No escaping lexical closures.** Blocks do not capture environments on creation. Non-escaping local named blocks work; closures over outer locals do not survive past their defining activation (verified `KeyError`). Fixing this in the interpreter would require capturing environments (or adding a closure-construction operator) without breaking inline `?`/`M`/`T`/`W` bodies that rely on running in current scope via `evb`. Documented accurately in `LANGUAGE.md` and [`Paradigm.md`](Paradigm.md).
2. **No tail-call optimization (TCO).** Python call stack limits recursion to a few thousand nested calls (exact threshold differs between `domus.py` and `domus_reference.py` around 3,500–4,000 for some call shapes; `10000` fails on both). Real TCO would require trampolining or evaluator-loop restructuring. Workaround: `W` and `T` loops (documented).
3. **Upward-mutating `:name` assignment.** `:x` updates outer existing bindings (including globals), so helper scratch variable names can clobber globals like `w` or `h`. This is intentional language semantics relied on by existing programs (`snake.dm`/`life.dm` mutate globals like `g`, `d`, `lv`, `s`, `f` through `:name` inside helper functions!). Documented with warnings and naming conventions.
4. **Dynamic scoping of stack/list blocks run via `~`, `?`, `T`, `M`, `W`.** Intentional (`evb` runs in current `D` so inline closures can access enclosing locals). Documented.
5. **Auto-execution of block-valued variables on lookup.** Required by idiomatic code (`dbl`, `cnt`, `step`), makes passing named functions as values require `{ f }` or `.` retrieval. Documented and tested (`named_block_autocall_breaks_M`).
6. **`+` concatenation on blocks returns a plain Python `list` (loses `C` tag).** Implementation consequence of `O.add` on `C(list)` subclass. Documented as gotcha (`TypeError` on `~`); composition idiom is wrapper block `{ f g }`.
7. **Not a purely functional language.** Mutable reference-typed lists/dicts, global RNG, side-effecting I/O — multi-paradigm by design, not an open bug.

---

## 6. Interpreter internals quick map (for future contributors)

Reference points in `domus.py` (golfed, 110 lines) and `domus_reference.py` (readable):

- `C(list)`, `F(list)`, `V(str)`: marker subclasses.
  - `C` = parsed code block (list of tokens). Pushed onto stack by `ev` (`if y in(C,F,int) or y is str: u(t)`).
  - `F` = temporary runtime closure object (`[tokens_block, *captured_scope_dicts]`) built during named lookup and immediately passed to `callcl`. Never stored or pushed.
  - `V` = symbol token wrapper subclassing `str` used during `L` lexing / `P` parsing so operators/variables (`V('}')`, `V(':x')`, `V('+')`) are distinguished from plain `str` string literals. `ev` dispatches `str` values (including `V`!) carefully via exact `type(t)` checks.
- `L(s)` — lexer: scans regex `R`, skips whitespace/comments, uses `ast.literal_eval` for `"..."` strings, converts `'x` char literals and escapes (`E` map: `n`, `t`, `r`, `0`, `\`), `_\d+` negatives, `\d+` ints, wraps symbols/identifiers as `V`.
- `P(t, p=0)` — recursive parser turning tokens into nested `C` blocks between `{` and `}`. Does not raise on unmatched `}` (open issue #1 above).
- `S` — global data stack (Python list). `p = S.pop`, `u = S.append`, `MK = object()` list literal marker.
- `D` — scope chain (list of dicts, `D[0]` global, `D[-1]` innermost). Each named function call (`callcl`) sets `D[:] = v[1:] + [{}]` and restores `D` in `finally`.
- `ev(g)` — main token loop (uses `y = type(t)` and **exact** `type(...)` comparisons, so `V` symbol tokens are `type(t) is V`, not `is str` — they are not pushed as string literals):
  - literals (`type(t) in (C, F, int)` or `type(t) is str`) pushed to `S`;
  - `[` pushes `MK`, `]` pops back to `MK` and pushes `a[::-1]` as `list`;
  - `:` (exact `t == ':'`) duplicates top (`u(S[-1])`);
  - `:name` (`str(t)[0] == ':'`) assigns `p()` into nearest dict on `D` containing `name`, else `D[-1]`;
  - otherwise lookup `t` on `D` from innermost outward:
    - `type(v) is F` → `callcl(v)`
    - `type(v) is C` → `callcl(F([v] + D[:i+1]))`
    - else → push `v`
    - if not found in `D` → call builtin `B[t]()` (raises `KeyError` if `t` is neither a variable nor a builtin — hence passing lowercase words from GolfScript or keywords like `if` to Domus raises `KeyError`).
- `evb(b)` — run block in current `D`: `ev(b[0] if type(b) is F else b)` (note: for an `F` object, `b[0]` is the inner `C` block — so even if `evb` receives an `F`, it ignores the `F`'s captured scope and runs `b[0]` in current `D`).
- `ex(v)` — `?` branch helper: push plain values, run `C`/`F` via `evb`.
- `Q()` — `?` ternary (`e=p(); t=p(); c=p(); ex(t if c else e)`).
- `W()` — while loop (`b=p(); a=p()`, runs `evb(a)` cond, pops boolean with `p()`, runs `evb(b)` body, catches `Br` break).
- `FT(m)` — `T` (`m=0`) and `M` (`m=1`) implementation: iterates `range(a)` if `type(a) is int` else `a` (note: `type(a) is int` exact check — booleans are ints in Domus anyway since booleans are represented as `0`/`1` ints). Catches `Br` (backtick `` ` ``) to break loops; inside `M`, `Br` breaks and returns list of completed items.
- `Br = EOFError` — internal loop-break signal thrown by backtick `` ` `` and caught by `W`, `FT`, and top-level `try: ev(...) except Br: pass`.
- Top-level entry: sets `sys.stdin` cbreak if TTY (restored via `atexit`), sets `D[0]['args']` from `sys.argv`, sets `sys.setrecursionlimit(20000)`, runs `ev(P(L(s))[0])`.

---

## 7. Reproducing verification quickly

Fast commands (seconds, not minutes):

```bash
cd /home/user/domus_submission
wc -c domus.py life.dm snake.dm lz.dm
python3 test_interpreter.py
DOMUS_INTERP="$PWD/domus_reference.py" python3 test_interpreter.py
python3 tests/test_minify.py
python3 domus.py life.dm 3 42
python3 domus.py snake.dm "ddddwwwaaa" 42
```

Full suite (takes ~7 minutes sequentially; do not run parallel copies alongside heavy jobs to avoid PTY timeout flakes):

```bash
python3 run_all_tests.py
```
