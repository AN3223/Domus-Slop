# Domus — Language Reference

> **Running:** `python3 domus.py prog.dm [args...]` or `python3 domus.py -e 'code' [args...]` (Python 3 only).
> `domus.py` is the golfed interpreter (~4.4 KB); `domus_reference.py` (~6.9 KB) is the identically-behaving un-golfed reference.
> `minify.py` is a verified whitespace/comment stripper that checks its own lexer equivalence.

Domus is a tiny **stack-based, concatenative** golf language inspired by Forth and PostScript.
Every program is a sequence of tokens executed left to right. There are **no keywords, no semicolons, no operator precedence, no parentheses for calls, and no function declaration syntax**.
It is **multi-paradigm**: lists and dicts are mutable and reference-typed (builtins `A` and `P` mutate in place), strings are immutable, and functional pipelines mix freely with imperative state.

## Running programs

```
python3 domus.py prog.dm [args...]
python3 domus.py -e 'code' [args...]
```
The CLI arguments after the script name are available in the variable `args` (a list of strings).

## Lexing & Whitespace

Tokens are recognized greedily in this exact order:
1. Whitespace (` `, `\t`, `\n`, ...) — skipped (only separates tokens that would otherwise merge).
2. Comments: `#` to end of line — skipped.
3. Strings: `"..."` with standard escapes (`\n`, `\t`, `\r`, `\0`, `\\`, `\"`, `\x41`, etc.). Strings are **8-bit latin-1 strings**: one char = one byte value `0..255`. Binary data is stored in strings. `s[i]` is a **1-char string**, not an int (`O` converts to int). Strings are **immutable** (use `+` concat, `,` slice, `A` or `+`).
4. Char literals: `'x` (two chars: quote `'` plus the character) → 1-char string `"x"`. Escapes also work: `'\n` (3 chars) → newline char, `'\0` → NUL, `'\t` → tab, `'\\` → backslash. Examples: `'A` is `"A"`, `'q` is `"q"`, `'\n` is newline. No trailing `'` needed.
5. Variable assignment: `:` followed by letters (`:[a-z]+`), e.g. `:x`, `:cnt` → pops top of stack and assigns to that variable.
6. Variable names: `[a-z]+` (one or more lowercase letters ONLY), e.g. `x`, `cnt`, `args`. (Uppercase `A`–`Z` are ALL builtins and can never be variables.)
7. Integers: `\d+` (non-negative digits). **Negative numbers use `_` prefix: `_1`, `_5`, `_42`** (note: `_` does NOT match `[a-z]`, so `1_2` would lex as `1`, `_2` — write `1 _2` with a space to be safe!). Unary minus is `-` only as binary subtraction; write `0 x -` to negate `x`.
8. Two-char operators: `<=`, `>=`, `!=`, `==`, `<<`, `>>` (note: `=` is equality; `==` is **find-from-start**, not equality!).
9. **Every other single non-whitespace character is its own self-delimiting token**: `+ - * / % & | ^ = < > ! ~ ? . , ; : \ $ ( ) [ ] { } @ ` `` ` `` ` etc.

### Spacing rule for golfed code
**No spaces are needed around any single-character operator or `{`, `}`, `[`, `]`.** Spaces are needed ONLY:
- between two `[a-z]` words (e.g. `w h` cannot be `wh`),
- between `:name` and a following `[a-z]` word (e.g. `:x y` not `:xy`),
- between two numbers (e.g. `35 46` not `3546`),
- between `<` and `=`, `>` and `=`, `!` and `=` if you want `< =` rather than `<=` (usually you WANT `<=`!).

**Use the verified minifier** to produce compact code with guaranteed identical token streams:
```
python3 minify.py spaced.dm golfed.dm
```
It removes comments and every space that can safely be removed, asserting `lex(output) == lex(input)`.

## The Stack
Program execution operates on a global stack `S` (push/pop on the right end). Notation below: `(a b -- c)` means stack had `a` below `b`, operator consumes both and pushes `c`.

## Data Types
- **Integer**: Python unbounded int. Booleans are integers `1` and `0` (no `True`/`False` type appears).
- **String**: 8-bit latin-1 string (code points `0..255`). Indexing `s i .` yields a 1-char string. Negative indices work: `s _1 .` is last char!
- **List**: Python list of values. Literals `[1 2 3]` build a list (`[` pushes a stack marker, values are pushed onto the stack, `]` collects everything back to the marker into a list in order). So `[x y z]` pushes the 3 values and wraps them into a 3-element list. `[]` pushes `[]` (empty list). Lists are **mutable and reference-typed** (assigning one variable to another aliases the same list; a slice such as `l 0 l L ,` copies the selected items into a new list).
- **Dict**: Python dict of any keys to values, created with `N` (pushes `{}`). Dicts are **mutable and reference-typed**. Indexing a dict with a missing key returns **`0`** (great for counters/grids!).
- **Code block**: `{ ... }` pushes a code block value (`C`) onto the stack WITHOUT executing it. Code blocks are **values**! See "Scoping model" below: they do **not** carry an environment.

## Stack Manipulation (punctuation)
| Op | Stack effect | Meaning |
|---|---|---|
| `:` | `x -- x x` | **Duplicate** top of stack (only bare `:` with no letters!). |
| `;` | `x -- ` | **Drop** top of stack. |
| `\` | `a b -- b a` | **Swap** top two items. |
| `$` | `a b -- a b a` | **Over**: copy second item from top to top. |
| `(` | `n -- n-1` | Decrement top integer by 1. |
| `)` | `n -- n+1` | Increment top integer by 1. |
| `[` `]` | values `-- [values]` | Collect stack items since matching `[` into a list (in push order). Nested lists work: `[[1 0] [0 1]]`. |

## Arithmetic, Bitwise, Comparison, Logic
All binary ops pop `b` (top) then `a` and push `f(a, b)`:

| Op | Meaning |
|---|---|
| `+` | `a + b`: numbers add, strings concatenate, lists concatenate (**returns a new list**). Two code blocks `+` produce an ordinary Python `list` — see Gotchas. |
| `-` | `a - b` (subtraction ONLY; `5-3` = `2`; negative literal is `_5`). |
| `*` | `a * b`. Special case: `list string *` → `string.join(list)` (e.g. `["a" "b"] "," *` → `"a,b"`). Otherwise normal multiplication (also `str int *` repeats string, `list int *` repeats list). |
| `/` | `a / b`. Special case: `string string /` → `a.split(b)` (e.g. `"a,b" "," /` → `["a","b"]`). Otherwise **floor division** (`_7 2 /` → `-4`). |
| `%` | `a % b` (Python modulo). |
| `<<`, `>>` | bit shifts. |
| `&`, `|`, `^` | bitwise AND, OR, XOR (on ints; `0`/`1` behave as logical AND/OR/XOR). No short-circuit (operands already on stack). |
| `=` | `1` if `a == b` else `0`. (Works on ints, strings, lists, dicts.) |
| `<`, `>`, `<=`, `>=`, `!=` | `1` or `0` comparisons. |
| `!` | logical not: `1` if top is `0`/`""`/empty/falsy else `0`. |
| `~` | **Dual meaning**: if top is a code block (literal `{...}`, from a `~` push, or retrieved from a list/dict), **execute it in the CURRENT scope with NO new local frame**; otherwise **bitwise NOT** (`~x` = `~int`). |

## Scoping model (read carefully!)

There are **two different ways to run a block**, and they use different scope chains. Understanding this distinction is essential.

**Blocks carry no environment.** A `{ ... }` literal pushes a `C` value: a plain list of tokens. A block value does **not** capture the scope in which it was created. Only a *named* lookup (`callcl`) constructs a temporary closure object (`F`), and that object is executed immediately and never escapes onto the stack.

Let `D` be the active scope chain (a list of dicts; `D[0]` is global), and let `S` be the shared data stack.

| Mechanism | Scope chain used | Fresh local frame? | Notes |
|---|---|---|---|
| Named lookup of a **block** (`callcl`) | `D[:i+1]` — current active scopes up to and including scope `i` where the name was found | **Yes**, one `{}` on top | Closure `F([v] + D[:i+1])` executed immediately; no parameters popped (arguments travel on `S`). |
| Named lookup of a **non-block** | none | No | Pushes the value; a `C` fetched from a list/dict by `.` is **not** auto-called. |
| `~` on a stack/list/dict block; bodies of `?`, `T`, `M`, `W` (`evb`) | Current active `D`, unchanged | **No** | Block tokens run inline at the execution site (dynamic scoping). |

### 1. Named lookup of a variable

- `:name` (e.g. `:x`, `:cnt`): pops value `v`. Looks through the chain **innermost → outermost**:
  - if `name` already exists in some scope on that chain, **updates it there** (like Python `nonlocal`/`global` lookup);
  - otherwise **creates `name` in the innermost scope**.
- `name` looks through the chain innermost → outermost (with index `i` being the scope where it is found):
  - if the value is a **code block** (`C`, e.g. `{ 2 * } :dbl`), `callcl` builds `F([v] + D[:i+1])` and runs it with that chain, adding one fresh local frame `{}` on top; the old chain is restored afterwards. **No parameters are popped** — arguments/results travel on the shared data stack `S`.
  - if the value is **not** a code block, it is simply pushed on `S`. **`C` values stored in lists/dicts are not auto-called**; only a *bare variable lookup* triggers `callcl`.

  Consequence: a named top-level function `f` sees `global` and its own fresh local frame — **not** the caller's locals:
  ```
  { y U } :f { 10 :y f } :app app
  # -> KeyError: 'y'
  ```
  `app`'s local `y=10` is not in `D[:0+1] = [global]` when `f` is found at global index 0.

### 2. Blocks executed via `~`, `?`, `T`, `M`, `W`

`~` (on a block), any **block** branch chosen by `?` (via `ex`), and the condition and body blocks of `T`, `M`, and `W` all go through `evb`, which calls `ev` on the block's **token list in the CURRENT active `D` chain**, with **no new local scope pushed**. Assignments such as `:z` inside them behave exactly like code written inline at that call site. Blocks that arrived on the stack, or were fetched from a list/dict with `.`, are therefore **dynamically scoped to the execution site**, not lexically scoped to where `{ ... }` was written.

Examples (each fenced block is runnable as written against both interpreters; output lines are Domus comments):

- A stack block run by `~` sees the **callee's** local `y=100` (not the caller's `10`):
  ```
  { 100 :y ~ U } :app { 10 :z { y } app } :caller caller
  # -> 100
  ```
- With no callee-local `y`, it falls back to the **global** `y=7` (not the caller-local `z`):
  ```
  7 :y { ~ U } :app { 10 :z { y } app } :caller caller
  # -> 7
  ```
- The caller's local `z` truly is unreachable from `app`:
  ```
  7 :y { ~ U } :app { 10 :z { z } app } :caller caller
  # -> KeyError: 'z'
  ```
- Watch out for shadowing via upward assignment: `7 :y { ~ U } :app { 10 :y { y } app } :caller caller` prints `10`, but not because `~` saw the caller's local — the caller's `10 :y` **mutated the global `y`** (see warning 4 below), so `~` found global `y=10`. The next block prints global `y` again after `app` returns, confirming the mutation (two `10`s total):
  ```
  7 :y { ~ U } :app { 10 :y { y } app y U } :caller caller
  # -> 10
  # -> 10
  ```
- Retrieving a block from a list with `.` does **not** execute it; `~` then runs it in the current scope:
  ```
  10 [ {2*} {5+} ] 1 . ~ U
  # -> 15
  ```
- A higher-order function that runs `M` uses its own named-call chain `[global, hof_local]`; a block from the caller referencing a caller-local fails:
  ```
  0 :map { M } :map { 10 :y [1 2 3] { y + } map U } :caller caller
  # -> KeyError: 'y'
  ```

### 3. Non-escaping local named blocks, and what does NOT work

A local block that is **called by name while its defining frame is still active** can read that frame's locals, because the defining frame lies within `D[:i+1]`:
```
{ 10 :y { y U } :inner inner } :outer outer
# -> 10
```
This also works when an intermediate function `mid` calls `inner`: `mid` is a new local frame on top, but `outer`'s frame is still present in the chain constructed from `inner`'s binding index.

**Domus does not support escaping lexical closures that retain their defining activation.** If `inner` is assigned to a pre-existing global name, its binding lives at global index `i=0`, so named lookup constructs `D[:1] = [global]` (+ fresh local) — even while `outer` is still running:
```
0 :inner { 10 :y { y U } :inner inner } :outer outer
# -> KeyError: 'y'
```
Calling it after `outer` returns fails for the same reason:
```
0 :inner { 10 :y { y U } :inner } :outer outer inner
# -> KeyError: 'y'
```
Assigning to an enclosing variable from an inner block after the outer function has returned cannot work either: the enclosing frame no longer exists. In short: named blocks behave lexically **relative to where the block variable is found**, not where the `{ ... }` text was written.

### 4. Assignment warning — `:x` mutates the nearest existing binding

`:x` creates a name **only if no `x` exists anywhere on the current chain**; otherwise it updates the nearest existing `x`, even a global:
```
1 :x { 2 :x } :f f x U
# -> 2     (global x was mutated)
```
```
20 :w { 99 :w } :f f w U
# -> 99    (clobbered global width w)
```
```
{ 5 :newname } :f f newname U
# -> KeyError: 'newname'   (local vanished)
```
For functional code, **choose helper parameter/local names distinct from globals and from outer function variables** (e.g. prefix scratch names like `ww`, and avoid generic `w`, `h`, `n`, `g` if they are globals), or pass values on the stack instead of binding outer names:
```
20 :w { :ww ww 2 * } :twice 7 twice U w U
# -> 14
# -> 20   (global w intact)
```

## Control Flow
All control words take code blocks from the stack. **Order matters — memorize these:**

- **`?` — Ternary / If-else**: stack `(cond then else -- ...)` → i.e. push `cond`, then `then`, then `else`, then `?`.
  - The condition and **both branch values are evaluated before `?` runs**. Only the **chosen branch block** is executed; the unchosen **block** is never run. A plain (non-block) branch value is just pushed, so an erroneous non-block branch *is* evaluated regardless.
  - If the chosen branch is a **code block**, it is executed in the current scope (values it pushes remain on the stack). If it is a **plain value** (int, string, list), it is simply **pushed on the stack**.
  - Examples:
    - `x 0 < { 0 x - } { x } ?` → absolute value. (The old example `x 0 < { 0 } { x } ?` returned `0` for negative `x`; use `0 x -` — remember `a b -` computes `a - b`.)
    - `x 5 > "big" "small" ? U` → prints `big` or `small` (value ternary, no braces needed!).
    - `1 { 7 } {} ? U` → prints `7` (use `{}` for an empty else branch; with a false condition the `U` would have nothing to print).
    - `1 { 42 } { 1 0 / } ? U` → `42` (the division-by-zero block never runs).
    - `1 { 42 } 1 0 / ? U` → `ZeroDivisionError` (the non-block branch value is evaluated before `?`).

- **`W` — While loop**: stack `({cond} {body} -- )` → push condition block, then body block, then `W`.
  - Repeats: run `cond` (must leave a truthy/falsy value on top of stack, which `W` pops); if truthy run `body`, repeat. Exits when `cond` is falsy.
  - Example: `0 :i { i 10 < } { i ) :i } W` (runs until `i` = 10). Or on stack without var: `0 { : 10 < } { 1 + } W`.

- **`T` — For loop (iteration)**: stack `(seq {body} -- )` → push sequence/int, then body block, then `T`.
  - If `seq` is an **integer `n`**, iterates `0, 1, ..., n-1`.
  - If `seq` is a **list** or **string**, iterates its elements (for strings: 1-char strings!).
  - **Before each body run, the loop item is PUSHED onto the stack.** Your body must consume it (`:i` to store in `i`, or use it directly, or `;` to drop it if unused). If your body leaves extra items on the stack, they accumulate!
  - Example: `5 { : 2 * U } T` prints `0 2 4 6 8`; `"" "abc" { + } T` builds `"abc"`.

- **`M` — Map (list comprehension)**: stack `(seq {body} -- result_list)` → push sequence/int, body block, `M`.
  - Like `T`, pushes each item (or `0..n-1` for int `n`) onto the stack and runs `body` **in the current scope via `evb`**, then **pops one value from the stack into the result list**.
  - Returns the list of all results. `body` must leave exactly one result on the stack per iteration.
  - Example: `5 { 2 * } M` → `[0, 2, 4, 6, 8]`; `"abc" { O } M` → `[97, 98, 99]`.

- **`` ` `` (backtick) — Break**: breaks out of the innermost enclosing `W`, `T`, or `M` loop immediately. (Inside `M`, breaks out and returns list of items collected so far — note: doesn't append a final item if broken before result push, so `M` break only appends items from completed iterations.) **Not for use inside `?` unless inside an enclosing loop.** At top level (no enclosing loop), `main` catches it and exits cleanly — you can use `` ` `` instead of `Q` to exit without forcing process exit code if desired (or just use `Q` to exit immediately with code 0).

## Builtins (single uppercase letters, all self-delimiting — NEVER need spaces around them)

| Op | Stack effect | Description |
|---|---|---|
| `A` | `list x -- list` | Append `x` to `list` **in place** (mutates the list) and push `list` back on stack. `[7] :l l 9 A ; l U` → `[7, 9]`. Works only on lists. |
| `B` | `o -- o'` | **Byte conversion**: if `o` is a string, returns **list of ints** (ASCII/byte codes 0..255). If `o` is a **list**, returns **string** by converting each int `0..255` to `chr(v)` (non-int elements passed through as chars in `''.join(...)` — only put ints or 1-char strings in it!). |
| `C` | `n -- char` | `chr(n)` for int `0..255` → 1-char string. |
| `O` | `char -- n` | `ord(s)` for 1-char string → int `0..255`. |
| `D` | `n -- int` | Random int in `0..n-1` (`random.randrange(n)`). |
| `E` | `a b -- min` | Minimum of two values (`min(a, b)`). |
| `J` | `a b -- max` | Maximum of two values (`max(a, b)`). |
| `F` | `s sub -- idx` | **Find**: if `s` is a **string**, returns index of substring `sub` (`s.find(sub)`) or `-1`. If `s` is a **list**, returns index of item `sub` in `s` (`s.index(sub)`) or `-1` (`ValueError` → `-1`). So `q f F` = index of `f` in list `q` (or `-1`). |
| `==` | `s sub start -- idx` | **Find from index**: `s.find(sub, start)` (C-speed substring search starting at byte position `start` — great for sliding-window LZ77!). Returns `-1` if not found. |
| `G` | `-- ` | Clear terminal (`ESC [ H ESC [ 2 J`) and flush stdout. |
| `H` | `path -- str` | Read file `path` in binary and return **latin-1 string** (bytes exact 0..255). If `path` is `"-"` or `""`, reads **all of stdin** (until EOF) instead! |
| `I` | `str -- n` | `int(str)` — parse decimal string (e.g. `args 0 . I`). |
| `K` | `-- str` | Non-blocking key read. Returns `""` if nothing pressed. Otherwise 1-char lowercased string (`"w"`, `"a"`, `"s"`, `"d"`, `"q"`, `"\n"`, etc.), with **arrow keys mapped**: Up→`"w"`, Down→`"s"`, Left→`"a"`, Right→`"d"`. On a TTY, stdin is in cbreak mode automatically (restored on exit). |
| `L` | `x -- n` | `len(x)` — length of string, list, or dict. |
| `N` | `-- dict` | New empty dict `{}`. |
| `P` | `coll key val -- coll` | `coll[key] = val` (mutates dict or list in place) and pushes `coll` back on stack. So `m k v P ;` updates dict `m` in place and drops the duplicate reference (since `m` still points to it!). Or `:m` to store back. **The collection is the FIRST of the three operands:** `N :m m "a" 1 P ; m U` → `{'a': 1}`. |
| `Q` | `-- ` | Exit process immediately with code `0` (`sys.exit(0)`). |
| `R` | `n -- list` | `[0, 1, ..., n-1]` as a list. |
| `S` | `x -- str` | `str(x)` — decimal string for ints (`-3` → `"-3"`). |
| `U` | `x -- ` | `print(x, flush=True)` — prints `x` (via Python `str(x)`, so lists print Python repr like `[1, 2]`, strings print raw UTF-8/latin-1 encoded via print) followed by newline. |
| `V` | `str -- ` | Write string **RAW** to stdout (latin-1 byte-exact for 0..255, or UTF-8 fallback if char >255) with **NO newline**, flushed immediately. Use `V` for terminal rendering and binary stdout output! |
| `X` | `n -- ` | Seed random number generator: `random.seed(n)`. Deterministic! |
| `Y` | `list -- n` | Sum of list of ints (`sum(list)`). |
| `Z` | `ms -- ` | Sleep `ms` milliseconds (`time.sleep(ms / 1000)`). |
| `@` | `path data -- ` | Write string `data` to file `path` in **binary** (all 256 byte values exact). If `path` is `"-"` or `""`, writes raw bytes to **stdout** instead. Stack order: **push path FIRST, then data, then `@`**: `"out.bin" data @`. |
| `args` | `-- list` | Global list of string arguments after the script name. `args 0 .` is first arg (`s[i]` indexing via `.` works on `args` list). |

## Encoding note on strings and `C` / `B` / `V` / `@` / `H`
Strings are 8-bit latin-1 strings (char codes `0..255`). `C` (`chr`), `O` (`ord`), and `B` (list-of-ints ↔ string) all expect char codes in `0..255`. **Keep every character you put into a binary string `<= 255`** (values above 255 make `V`/`@` fall back to UTF-8 encoding, which expands bytes `>= 128`!). `V` and `@` write each char `0..255` as its exact single byte. `H` reads any file into an exact latin-1 string.

## Gotchas Checklist (avoid these and you'll save hours)
1. `:` is dup; `:x` is assignment. Never write `: x` intending assignment — `: x` is dup then variable `x` lookup!
2. Order of `.` (index): `container key .` (`list idx .`, `dict key .`). `"hello" 1 .` → `"e"`. Same for `F` (`list item F`, `str substr F`). Dicts return `0` for missing keys.
3. Order of `,` (slice): `coll start length ,` → `coll[start : start+length]` (if `length` is negative, `coll[start:]` to end!). Example: `s i 1 ,` = 1-char substring at `i`.
4. Order of `P` and `A`: `coll key val P` and `coll val A` leave `coll` on the stack. Use `:var` to store it or `;` to drop the extra reference. Strings do NOT support `P` (immutable) — use `s[:i] + new + s[i+1:]` via `,` and `+`, or build a list of chars and convert with `B`.
5. `T` pushes loop variable on stack; `W` does NOT push anything on stack; `M` expects exactly one result value left on stack per iteration. Inside `M`, do not assign variables in a way that leaves values on stack — `:x` pops its value cleanly.
6. Negative numbers use `_`: `_1`, `_5` — never `-1` (`-1` lexes `-` operator then `1` integer!). Write `_1` or `_1` preceded by space when following a digit (`k 1-` — careful! `k` `1` `-` = `k - 1` because `1` matches `\d+` before `-`! Verify: `k1-` lexes `'k'`, `1`, `'-'` — yes! `1-` is `1` then `-`, which computes `k - 1`! Only `1` followed by `_2` might merge? `_` starts with underscore not digit so `1_2` lexes `1`, `_2` — minify.py verifies exact token equivalence anyway).
7. All `U` outputs get a trailing newline and UTF-8 encode chars; `V` outputs raw bytes with no newline. For binary compression output to stdout or terminal grids, prefer `V` and `@`.
8. Integer division `/` floors toward negative infinity (`_7 2 /` = `-4`). Modulo `%` is Python modulo.
9. **A named block variable is auto-called on lookup.** `{2*} :dbl [1 2 3] dbl M U` fails with `IndexError`: `dbl` runs immediately during lookup, consuming the list before `M`. Wrap it in another block (`{ dbl }`) to pass it to a higher-order function; see cookbook below.
10. **Blocks cannot be concatenated with `+`.** `{2*} {3*} +` produces an ordinary Python `list` (e.g. `[2, '*', 3, '*']`), *not* a `C` block, so `~` on it fails with `TypeError: bad operand type for unary ~: 'list'`. Compose functions by writing a wrapper block `{ f g }` instead.
11. **No escaping lexical closures** (see "Scoping model"): assigning a local block to a global does NOT preserve its defining frame. Blocks executed via `~`/`?`/`T`/`M`/`W` are dynamically scoped to the execution site.
12. **No tail-call optimization.** Every Domus call recurses through Python (`callcl` → `ev` → lookup → `callcl`…), so one Domus call consumes several Python stack frames. The interpreters set `sys.setrecursionlimit(20000)`, but the effective limit is far lower and depends on the Python build and call path: in our runs a tail-recursive counter reached 3000 successfully on both interpreters, 10000 raised `RecursionError` on both, and around 3500–4000 the golfed and reference interpreters already differed. Do not rely on a specific bound; expect only **a few thousand nested calls**. Rewrite deep recursion as iteration (`W` or `T`) with explicit state on the stack or in variables, e.g. `0 :i 0 :acc { i 10 < } { i acc + :acc i ) :i } W acc U` → `45`.

## Functional Programming Idioms (Cookbook)

Every fenced block below is runnable as written against **both** `domus.py` and `domus_reference.py`; the `#` lines are Domus comments recording the documented output.

**Anonymous block application with `~`** — push operands, then a block, then `~`:
```
5 { 2 * } ~ U
# -> 10
```

**Named functions & stack-based parameters** — a named block auto-runs on lookup; arguments/results live on the stack, no parameter list:
```
{ 10 + } :addten 7 addten U
# -> 17
```

**Function-as-value wrapper** — to pass a *named* function to a higher-order function, write `{ f }` so lookup of `f` happens inside the new block, not before the HOF:
```
{ 2 * } :dbl [1 2 3 4] { dbl } M U
# -> [2, 4, 6, 8]
```

**Higher-order `apply` / `map` taking blocks from the stack** — `~` and `T`/`M` run their blocks in the *current* scope via `evb`:
```
{ ~ } :apply 21 { 2 * } apply U
# -> 42
{ M } :maphof [1 2 3 4] { 10 + } maphof U
# -> [11, 12, 13, 14]
```

**`M` over a list or an integer range** — stack effect `(seq {body} -- result_list)`: `M` pushes each item (or `0..n-1` for an int `n`), runs `body` in the current scope, then pops **one** result per iteration into a new list:
```
5 { 2 * } M U
# -> [0, 2, 4, 6, 8]
"abc" { O } M U
# -> [97, 98, 99]
```

**Fold/reduce with `T` and a stack accumulator** — keep one accumulator on the stack *beneath* each loop item; the body combines them and leaves the new accumulator:
```
0 [1 2 3 4 5] { + } T U
# -> 15
1 [1 2 3 4 5] { * } T U
# -> 120
```

**Pure (non-mutating) filter via fold + list concatenation** — `+` on lists returns a **new** list; `?` runs only the chosen branch block, so the other branch's `[]` is never built:
```
[] [1 2 3 4 5 6] { :v v 2 % ! { [v] } { [] } ? + } T U
# -> [2, 4, 6]
```

**Composition** — `{ f g }` is `g ∘ f`: values flow on the stack, so `f` transforms the input and `g` transforms its result. (Do **not** try `{2*} {3*} +` — see Gotchas.)
```
{ 2 * } :f { 3 + } :g { f g } :comp 5 comp U
# -> 13
```

**Stack-based partial application** — there is **no automatic currying**. Leave pre-supplied operands on the stack for a later block; binary ops compute `a - b` where `a` is the *lower* stack item and `b` the top:
```
10 20 30 { + + } ~ U
# -> 60    (10 + 20 + 30)
10 32 { - } ~ U
# -> -22   (10 - 32)
32 10 { - } ~ U
# -> 22    (32 - 10)
```

**Lazy conditional branches** — only the chosen **block** runs (the condition and any plain branch *values* are still evaluated first):
```
1 { 42 } { 1 0 / } ? U
# -> 42    (division never happens)
```

**Recursion** works, but see the no-TCO note above. The classic factorial (with a distinct global name `fact`) prints `720` for input 6:
```
{ :n n 1 > { n n 1 - fact * } { 1 } ? } :fact 6 fact U
# -> 720
```

**Blocks as data** — retrieval from a list or dict via `.` never auto-calls; `~` then runs the block in the current scope. `P` pushes the collection back, so drop the duplicate with `;` when it is already stored in a variable:
```
10 [ {2*} {5+} ] 1 . ~ U
# -> 15
N :ops ops "d" { 2 * } P ; 10 ops "d" . ~ U
# -> 20
```

**Multi-paradigm mix** — strings are immutable (`+` builds a new string), lists/dicts are mutable and reference-typed (`A`/`P` mutate in place and push the collection back):
```
"hi" :s [1] :l s "!" + U l 9 A U s U l U
# -> hi!
# -> [1, 9]
# -> hi
# -> [1, 9]
```

## Examples (all tested against both interpreters)

Add 2 numbers and print: `2 3+U` → `5`

Factorial of 5:
```
{ :n n 1 > { n n 1 - fact * } { 1 } ? } :fact 5 fact U
# -> 120
```

Dictionary character frequency (`m ch` looks up the old count, missing keys default to `0`; `)` increments; `P` mutates the dict in place and pushes it back, so `;` drops that duplicate and leaves the stack clean each iteration):
```
N :m "aabca" { :ch m ch m ch . ) P ; } T m U
# -> {'a': 3, 'b': 1, 'c': 1}
```

Dictionary with integer byte keys (using `O` to turn chars into ints):
```
N :m "aabca" { O } M { :k m k m k . ) P ; } T m U
# -> {97: 3, 98: 1, 99: 1}
```
