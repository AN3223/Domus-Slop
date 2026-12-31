# Domus — Analysis Notes

This directory collects our analyses of the **Domus** programming language and its accompanying programs (Conway's Game of Life, Snake, and LZ77). It lives inside the main Domus git repository so these findings stay versioned alongside the code they describe.

- **Repository root:** [`../README.md`](../README.md)
- **Language specification:** [`../LANGUAGE.md`](../LANGUAGE.md)
- **State described here:** git commit `8f26ff4` (`8f26ff4f138485e3185d2bd0be78a9d16e09cbb7`) on branch `main`, plus this analysis documentation commit. At this state `domus.py` is **4,480 bytes**, `life.dm` is **253 bytes**, `snake.dm` is **441 bytes**, `lz.dm` is **335 bytes** (interpreter + 3 programs = **5,509 bytes**), and the full regression suite passes (`run_all_tests.py`, exit code 0).
- **How code examples are formatted:** Domus snippets in these files are runnable via `python3 domus.py -e '<code>'` (and `domus_reference.py`). Lines starting with `# ->` inside Domus code blocks are **Domus comments** giving the verified expected output; failing examples list the expected Python exception class (`KeyError`, `IndexError`, `TypeError`, `ZeroDivisionError`, `RecursionError`). Each snippet was verified against **both** `domus.py` and `domus_reference.py`.

## Contents

| File | Topic | What it covers |
|---|---|---|
| [`Paradigm.md`](Paradigm.md) | **Functional programming & language paradigm** | Why Domus is concatenative and multi-paradigm rather than purely functional. Verified FP capabilities (first-class `{...}` blocks, higher-order `apply`/`map`, `M` map, `T` stack-accumulator folds, pure filter, composition, partial application via stack, lazy `?`, recursion/mutual recursion), tested examples, and exact scoping/closure semantics (`callcl` vs `evb`, why escaping lexical closures fail with `KeyError`, upward `:name` assignment, lack of TCO). |
| [`Expressivity.md`](Expressivity.md) | **Syntax ↔ expressivity relationship** | Syntax as compression of structural information; `{...}` unifying functions/branches/loops; `?` handling both plain values and blocks (and the real `{42}` → `42` 2-byte optimization in `life.dm`); stack as implicit communication; overloaded operators (`*`, `/`, `~`, `+`); character-alphabet tokenization (`A–Z` commands vs `[a-z]+` variables, `_5` avoiding GolfScript-style `5-3` collisions, `: name` dup vs `:name` assignment); cognitive cost vs syntactic simplicity; open ideas (authoring-to-compact compiler, Minimum Description Length framing). |
| [`PeerLanguages.md`](PeerLanguages.md) | **Comparison with other code-golf & stack languages** | Full cross-language comparison starting from Rosetta Code's Game of Life page (why pure golf languages are absent from Rosetta Code, API-verified categories and Esolangs findings). Deep **GolfScript** comparison (verified from official `golfscript.rb` source and live runs, side-by-side programs, 7 key differences), **CJam** (`?`, `w`, `'c`, variable model), **PostScript** (Rosetta Code Life code analysis, byte strings, procedures), **Forth**, **FALSE**, **Burlesque**, **Quackery**, **Factor**, **Joy**, **RPL**, **05AB1E**, **Vyxal**, **K**, **BQN**, **Uiua** (right-to-left verified), **Jelly**, **Pyth**. Real Life/Snake/LZ77 byte-count comparisons with spec/codepage caveats and a calibrated 10-axis similarity score table (winner: GolfScript, then CJam). |
| [`ProjectStatus.md`](ProjectStatus.md) | **Audit results, test evidence & open issues** | Verified byte counts and full regression suite results at `8f26ff4` (interpreter tests run on both interpreters), checklist of issues **already fixed** vs issues **still open** (e.g., silent unmatched `}` acceptance, `README.md` `4095` vs `4050` LZ window text, `RecursionError` handling, Unix-only `termios`/`tty`, deferred interpreter builtins, non-implemented TCO and escaping closures), plus a quick map of `domus.py` internals (`C`/`F`/`V` types, `ev`/`evb`/`ex`/`callcl`, `S`/`D`). |

## Quick navigation by question

- *"Does Domus have functional programming / closures?"* → [`Paradigm.md`](Paradigm.md) (short answer: strong FP idioms, no escaping closures, not purely functional).
- *"Why is Domus's syntax so expressive in so few bytes?"* → [`Expressivity.md`](Expressivity.md).
- *"What language is Domus most like, and how do its Game of Life / Snake / LZ77 sizes compare?"* → [`PeerLanguages.md`](PeerLanguages.md) (short answer: GolfScript core + CJam token glyphs + PostScript byte strings + Forth terminal I/O; Game of Life listings on Rosetta Code alone miss GolfScript/CJam).
- *"What bugs or open items remain, and what tests pass?"* → [`ProjectStatus.md`](ProjectStatus.md).
