# Domus — a code-golf language, plus Life, Snake, and LZ77 written in it

All programs are **written in as little code as possible** and **tested against independent Python oracles, binary fuzz corpora, and real pseudo-terminal (PTY) sessions**.

## What is Domus?

**Domus** is a **stack-based, concatenative** language (Forth / PostScript / GolfScript family) designed for minimal code:

- **No keywords, no semicolons, no parentheses for calls, no operator-precedence table.** Tokens run left to right on a single data stack.
- **Everything is a value:** `{ ... }` is a code block (used for functions, `if`/`else` bodies, and loops); `[ ... ]` builds a list.
- **Single-character self-delimiting tokens:** uppercase letters `A–Z` and punctuation are commands that need no surrounding spaces (`16*w`, `o B @`); lowercase letters (`[a-z]+`) are variables (`:x` stores, `x` loads); numbers are digits (`_5` is `-5`); `'x` is a 1-character string literal.
- **Lexically scoped named local functions, dynamically scoped code blocks, lists, dicts, and bignum arithmetic** (code blocks are first-class values; scoping rules are documented in `LANGUAGE.md`. Python `int` bignum arithmetic powers bit-parallel tricks too).
- **Built-in byte-exact I/O and terminal primitives:** strings are Latin-1 (`0..255` ↔ one byte), so binary compression works with ordinary strings; `H`/`@` read/write files or stdin/stdout (`"-"`); `K` reads non-blocking keys (mapping arrow keys to `w`/`a`/`s`/`d`); the interpreter puts a TTY into cbreak mode on start and restores it on exit.

Full reference: **`LANGUAGE.md`**. Examples: `python3 domus.py -e '6 7*U'` prints `42`.

## Code-size budget (bytes on disk, exact)

| Deliverable | File | Bytes | What it does |
|---|---:|---:|---|
| **Domus interpreter (golfed)** | `domus.py` | **4,480** | Complete interpreter in Python (no C libraries, stdlib only) |
| Domus interpreter (un-golfed reference) | `domus_reference.py` | 6,867 | Readable reference; behaviorally identical to `domus.py` |
| Verified whitespace minifier | `minify.py` | 1,439 | Strips comments/whitespace and asserts identical token streams |
| **Conway's Game of Life** | `life.dm` | **253** (1 line) | 20×16 toroidal Life, interactive animation **and** headless mode |
| **Classic Snake** | `snake.dm` | **441** (1 line) | 24×16 Snake, interactive WASD/arrows + headless scripted moves |
| **LZ77 compression** | `lz.dm` | **335** (1 line) | **Both** compressor and decompressor (lossless on all 256 byte values) |
| **Total (interpreter + all 3 programs)** | | **5,509** | |

Readable, commented source for the three `.dm` programs is in `src/`; running `python3 minify.py src/<name>.dm <name>.dm` reproduces each `.dm` file **byte-for-byte** (checked by `tests/test_minify.py`).

## Running the programs

Run these from this directory.

### 1. Conway's Game of Life (`life.dm`, 253 bytes)
- **Interactive** (animated terminal, `q` quits):
  ```bash
  python3 domus.py life.dm
  ```
- **Deterministic headless** (prints the board after `N` generations from seed `SEED`):
  ```bash
  python3 domus.py life.dm 16 42
  ```

Rules: standard B3/S23 (`alive' = (neighbors == 3) or (neighbors == 2 and alive)`) on a toroidal 20×16 wrap-around board. `#` = alive, `.` = dead.

### 2. Classic Snake (`snake.dm`, 441 bytes)
- **Interactive**: `W`/`A`/`S`/`D` **or arrow keys** to steer, `Q` to quit. Opposite-direction reversals are ignored, walls and self-collisions kill, eating food (`*`) grows the snake and scores 1 point, food never spawns inside the snake body.
  ```bash
  python3 domus.py snake.dm
  ```
- **Headless**: `python3 domus.py snake.dm "<moves>" <seed>` where `<moves>` is a string over `wasd` (e.g. `"dsaw"`). Runs those moves deterministically and prints `score=... alive=...` plus the 24×16 grid (`@` head, `o` body, `*` food, `.` empty).
  ```bash
  python3 domus.py snake.dm "ddddwwwaaa" 42
  ```

### 3. LZ77 lossless compression (`lz.dm`, 335 bytes)
Compresses and decompresses binary data (files or Unix pipes) — **both halves in one 335-byte Domus file**.

- **File mode:**
  ```bash
  python3 domus.py lz.dm c input.bin compressed.lz   # compress
  python3 domus.py lz.dm d compressed.lz output.bin  # decompress (byte-identical)
  cmp input.bin output.bin
  ```
- **Pipe mode** (`-` or omitted path means stdin/stdout):
  ```bash
  cat input.bin | python3 domus.py lz.dm c - | python3 domus.py lz.dm d - > restored.bin
  ```

**Format (custom LZ77 / LZSS variant):**
- 4095-byte sliding window, match lengths 4–19 (packed into 16-bit token `code = 16*dist + (len-4) + 256`).
- Literal non-zero byte `b` → 1 byte `[b]`.
- Literal zero byte → 2 bytes `[0, 0]`.
- Match → 3 bytes `[0, code // 256, code % 256]` (every header byte `< 256` by construction, so there is no accidental Unicode/UTF-8 expansion).
- Decompression copies byte-by-byte, so overlapping RLE-style matches (`dist=1`) work naturally.

Because literals are byte-aligned (no bit packing or per-match flag overhead for non-zero literals), **incompressible random data expands by at most ~0.4%** (plus ≤1 byte for NUL escaping), while repetitive data compresses ~**6.33×**.

## Testing

Everything has already been run and passes. To re-run the complete test suite from this directory:

```bash
python3 run_all_tests.py
```

or individually:

| Test file | Coverage | Result |
|---|---|---|
| `test_interpreter.py` | Core language primitives plus scoping/dynamic-block closure semantics, functional idioms, recursion, list/dict/string ops, binary file/stdin I/O over all 256 byte values, real PTY cbreak mode, arrow-key mapping, and terminal restoration | **PASS** |
| `tests/test_minify.py` | Token-identical minification on tricky literals/comments/operators, plus exact reproduction of `life.dm`, `snake.dm`, `lz.dm` from `src/` | **PASS** |
| `tests/test_life.py` | **264** differential cases vs an independent Python Life oracle (33 seeds × 8 generation counts, exact output match), determinism, plus a **real PTY interactive test** (rendering, `q` quit, exit code 0) | **PASS** |
| `tests/test_snake.py` | **2,990** differential cases vs an independent Python Snake oracle (129 with food eaten), body-count/score/food invariants, explicit reversal/self-collision tests, plus a **real PTY interactive test** (arrow keys & WASD, `q` quit, terminal restored) | **PASS** |
| `tests/test_lz.py` | **60** binary-exact file round-trips + **5** stdin/stdout pipe round-trips: empty, 1-byte NUL/`0xFF`, all 256 byte values, 100 KB runs, 65,536-byte window boundaries, 30 random fuzz inputs, Python source corpora, mixed text/binary, plus expansion bound `< 1.05×` on random data | **PASS** |

`python3 run_all_tests.py` runs `test_interpreter.py` against **both** `domus.py` and `domus_reference.py`; the application and minifier tests run against `domus.py` by default. To check the interpreter tests against the reference interpreter manually: `DOMUS_INTERP=$PWD/domus_reference.py python3 test_interpreter.py`.

Additional manual cross-checks performed during development: 300+ random program differential comparisons between `domus.py` and `domus_reference.py` (100% identical stdout) and running `life.dm` / `snake.dm` on both interpreters with byte-identical output.

## Repository layout

```
domus_submission/
├── domus.py               # Golfed Domus interpreter (4,480 B)
├── domus_reference.py     # Un-golfed reference interpreter (6,867 B)
├── minify.py              # Verified Domus minifier
├── LANGUAGE.md            # Complete language specification
├── life.dm                # Life, minified (253 B)
├── snake.dm               # Snake, minified (441 B)
├── lz.dm                  # LZ77 compress+decompress, minified (335 B)
├── src/                   # Readable, commented sources of the three .dm files
│   ├── life.dm
│   ├── snake.dm
│   └── lz.dm
├── run_all_tests.py       # Runs the whole suite in one command
├── test_interpreter.py    # Interpreter unit + PTY tests
└── tests/
    ├── test_minify.py
    ├── test_life.py
    ├── test_snake.py
    └── test_lz.py
```
