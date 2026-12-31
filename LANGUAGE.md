# Domus — Language Reference

> **Running:** `python3 domus.py prog.dm [args...]` or `python3 domus.py -e 'code' [args...]` (Python 3 only).
> `domus.py` is the golfed interpreter (~4.4 KB); `domus_reference.py` (~6.9 KB) is the identically-behaving un-golfed reference.
> `minify.py` is a verified whitespace/comment stripper that checks its own lexer equivalence.

Domus is a tiny **stack-based, concatenative** golf language inspired by Forth and PostScript.
Every program is a sequence of tokens executed left to right. There are **no keywords, no semicolons, no operator precedence, no parentheses for calls, and no function declaration syntax**.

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
9. **Every other single non-whitespace character is its own self-delimiting token**: `+ - * / % & | ^ = < > ! ~ ? . , ; : \ $ ( ) [ ] { } @ `` ` `` ` etc.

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
- **List**: Python list of values. Literals `[1 2 3]` build a list (`[` pushes a stack marker, values are pushed onto the stack, `]` collects everything back to the marker into a list in order). So `[x y z]` pushes the 3 values and wraps them into a 3-element list. `[]` pushes `[]` (empty list). Lists are **mutable and reference-typed** (copying a list variable `a b` aliases the same list; slice `l 0 l L ,` makes a shallow copy).
- **Dict**: Python dict of any keys to values, created with `N` (pushes `{}`). Dicts are **mutable and reference-typed**. Indexing a dict with a missing key returns **`0`** (great for counters/grids!).
- **Code block**: `{ ... }` pushes a code block value onto the stack WITHOUT executing it. Code blocks are **values**!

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
| `+` | `a + b`: numbers add, strings concatenate, lists concatenate (returns new list). |
| `-` | `a - b` (subtraction ONLY; `5-3` = `2`; negative literal is `_5`). |
| `*` | `a * b`. Special case: `list string *` → `string.join(list)` (e.g. `["a" "b"] "," *` → `"a,b"`). Otherwise normal multiplication (also `str int *` repeats string, `list int *` repeats list). |
| `/` | `a / b`. Special case: `string string /` → `a.split(b)` (e.g. `"a,b" "," /` → `["a","b"]`). Otherwise **floor division** (`_7 2 /` → `-4`). |
| `%` | `a % b` (Python modulo). |
| `<<`, `>>` | bit shifts. |
| `&`, `|`, `^` | bitwise AND, OR, XOR (on ints; `0`/`1` behave as logical AND/OR/XOR). No short-circuit (operands already on stack). |
| `=` | `1` if `a == b` else `0`. (Works on ints, strings, lists, dicts.) |
| `<`, `>`, `<=`, `>=`, `!=` | `1` or `0` comparisons. |
| `!` | logical not: `1` if top is `0`/`""`/empty/falsy else `0`. |
| `~` | **Dual meaning**: if top is a code block (literal `{...}` or from a `~` push), **execute it in the CURRENT scope**; otherwise **bitwise NOT** (`~x` = `~int`). |

## Variables & Scoping (read carefully!)
- `:name` (e.g. `:x`, `:cnt`): pops value `v`. Looks through the **scope chain from innermost to outermost**:
  - if `name` already exists in some scope on that chain, **updates it there** (like Python `nonlocal`/`global` lookup);
  - otherwise **creates `name` in the current innermost local scope**.
- `name` (e.g. `x`, `cnt`): looks through scope chain innermost→outermost:
  - if found value is a **code block** (`{...}` stored as a variable, e.g. `{ 2 * } :dbl`): **calls it as a function** in a **new local scope** (pushed on top of the lexical scope chain up to and including the scope where `name` was found). When the block finishes (or raises nothing — blocks do NOT implicitly return stack values to a caller's variable; results stay on the stack `S`!), the local scope is popped.
  - if found value is **not** a code block: **pushes the value** onto the stack.

**Practical rules that follow (IMPORTANT):**
1. Top-level code runs in global scope `D[0]`. Variables defined at top level (`24 :w`, `[ ] :q`) are globals.
2. A function defined at top level (`{ ... } :tick`) runs with lexical chain `[global, tick_local]`:
   - Referencing global `w` or `q` works.
   - Assigning `:q` updates global `q` (because `q` exists in `global`).
   - Assigning `:tmp` (a name NOT in `global`) creates `tmp` in `tick_local`, which disappears when `tick` returns — so helper functions **never leak temporary variables**.
   - **Warning**: do not assign `:name` inside a function to a name that happens to be a global constant you wanted to keep! E.g., if `w` is board width, don't use `:w` as a scratch local in a helper.
3. Functions defined **inside** another function capture the enclosing scope chain (true lexical closures). Assigning to the enclosing function's variables updates them even after the outer function has returned!
4. Inline code blocks executed by `?`, `W`, `T`, `M`, or `~` run **in the current scope** (no new scope pushed). So `{ k :w }` inside a `?` branch inside function `f` updates `f`'s `w`.

## Control Flow
All control words take code blocks from the stack. **Order matters — memorize these:**

- **`?` — Ternary / If-else**: stack `(cond then else -- ...)` → i.e. push `cond`, then `then`, then `else`, then `?`.
  - Executes `then` if `cond` is truthy (nonzero), else executes `else`.
  - If the chosen branch is a **code block**, it is executed in the current scope (if a block returns values by pushing them on the stack, they remain on the stack). If it is a **plain value** (int, string, list), it is simply **pushed on the stack**.
  - Examples:
    - `x 0 < { 0 } { x } ?` → absolute value.
    - `x 5 > "big" "small" ? U` → prints `big` or `small` (value ternary, no braces needed!).
    - `flag { ... } {} ?` → `if flag { ... }` (use `{}` for empty else).

- **`W` — While loop**: stack `({cond} {body} -- )` → push condition block, then body block, then `W`.
  - Repeats: run `cond` (must leave a truthy/falsy value on top of stack, which `W` pops); if truthy run `body`, repeat. Exits when `cond` is falsy.
  - Example: `0 :i { i 10 < } { i ) :i } W` (runs until `i` = 10). Or on stack without var: `0 { : 10 < } { 1 + } W`.

- **`T` — For loop (iteration)**: stack `(seq {body} -- )` → push sequence/int, then body block, then `T`.
  - If `seq` is an **integer `n`**, iterates `0, 1, ..., n-1`.
  - If `seq` is a **list** or **string**, iterates its elements (for strings: 1-char strings!).
  - **Before each body run, the loop item is PUSHED onto the stack.** Your body must consume it (`:i` to store in `i`, or use it directly, or `;` to drop it if unused). If your body leaves extra items on the stack, they accumulate!
  - Example: `5 { : 2 * U } T` prints `0 2 4 6 8`; `"" "abc" { + } T` builds `"abc"`.

- **`M` — Map (list comprehension)**: stack `(seq {body} -- result_list)` → push sequence/int, body block, `M`.
  - Like `T`, pushes each item (or `0..n-1` for int `n`) onto the stack and runs `body`, then **pops one value from the stack into the result list**.
  - Returns the list of all results. `body` must leave exactly one result on the stack per iteration.
  - Example: `5 { 2 * } M` → `[0, 2, 4, 6, 8]`; `"abc" { O } M` → `[97, 98, 99]`.

- **`` ` `` (backtick) — Break**: breaks out of the innermost enclosing `W`, `T`, or `M` loop immediately. (Inside `M`, breaks out and returns list of items collected so far — note: doesn't append a final item if broken before result push, so `M` break only appends items from completed iterations.) **Not for use inside `?` unless inside an enclosing loop.** At top level (no enclosing loop), `main` catches it and exits cleanly — you can use `` ` `` instead of `Q` to exit without forcing process exit code if desired (or just use `Q` to exit immediately with code 0).

## Builtins (single uppercase letters, all self-delimiting — NEVER need spaces around them)

| Op | Stack effect | Description |
|---|---|---|
| `A` | `list x -- list` | Append `x` to `list` **in place** (mutates the list) and push `list` back on stack. So `q np A :q` appends `np` to `q` and stores `q` back. Works only on lists. |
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
| `P` | `coll key val -- coll` | `coll[key] = val` (mutates dict or list in place) and pushes `coll` back on stack. So `m k v P ;` updates dict `m` in place and drops the duplicate reference (since `m` still points to it!). Or `:m` to store back. |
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
2. Order of `.` (index): `list idx .` (container first, index on top). `"hello" 1 .` → `"e"`. Same for `F` (`list item F`, `str substr F`).
3. Order of `,` (slice): `coll start length ,` → `coll[start : start+length]` (if `length` is negative, `coll[start:]` to end!). Example: `s i 1 ,` = 1-char substring at `i`.
4. Order of `P` and `A`: `coll idx val P` and `coll val A` leave `coll` on the stack. Use `:var` to store it or `;` to drop the extra reference. Strings do NOT support `P` (immutable) — use `s[:i] + new + s[i+1:]` via `,` and `+`, or build a list of chars and convert with `B`.
5. `T` pushes loop variable on stack; `W` does NOT push anything on stack; `M` expects exactly one result value left on stack per iteration. Inside `M`, do not assign variables in a way that leaves values on stack — `:x` pops its value cleanly.
6. Negative numbers use `_`: `_1`, `_5` — never `-1` (`-1` lexes `-` operator then `1` integer!). Write `_1` or `_1` preceded by space when following a digit (`k 1-` — careful! `k` `1` `-` = `k - 1` because `1` matches `\d+` before `-`! Verify: `k1-` lexes `'k'`, `1`, `'-'` — yes! `1-` is `1` then `-`, which computes `k - 1`! Only `1` followed by `_2` might merge? `_` starts with underscore not digit so `1_2` lexes `1`, `_2` — minify.py verifies exact token equivalence anyway).
7. All `U` outputs get a trailing newline and UTF-8 encode chars; `V` outputs raw bytes with no newline. For binary compression output to stdout or terminal grids, prefer `V` and `@`.
8. Integer division `/` floors toward negative infinity (`_7 2 /` = `-4`). Modulo `%` is Python modulo.

## Examples (all tested)

Add 2 numbers and print: `2 3+U` → `5`
Factorial of 5:
```
{ :n n 1 > { n n 1 - fact * } { 1 } ? } :fact 5 fact U
```
Dictionary counter frequency:
```
N :m "aabca" { O } M { :k m k 1 + m k P ; } T m U   # P leaves m on stack -> drop with ;
```
Correct dict counting without P's return leftover:
```
N :m "aabca" { O m \ 1 + m \ P ; } T m U   # complex; simpler:
N :m "aabca" { :ch m ch . 1 + m ch ... }  # see below simplest:
N :m "aabca" { :ch m ch . ) m \ P ; } T m U
```
Even simpler dict increment (store key in var `ch`, then `m ch m ch . ) P ;`):
```
N :m "aabca" { :ch m ch m ch . ) P ; } T m U
```
Trace: `m` (dict), `ch` (key), `m ch .` (old count, 0 default), `)` (+1), `P` (set m[ch]=count+1, push m), `;` (drop pushed m). Clean and leaves stack empty at end of each iteration!
