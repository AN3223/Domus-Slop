# Domus Compared with Code-Golf and Concatenative Languages

> **Scope:** Technical comparison of Domus with code-golf languages and related stack/array languages. Analyzed Domus revision: git commit `8f26ff4` (`life.dm` = 253 B, `snake.dm` = 441 B, `lz.dm` = 335 B, `domus.py` = 4,480 B).
> **Citation convention:** External language claims are linked inline to primary documentation, official interpreter sources, Rosetta Code task sections, or Code Golf SE answers. Domus facts are linked to files in this repository.

---

## 1. Executive summary

**Most similar code-golf language to Domus: [GolfScript](https://github.com/darrenks/golfscript/blob/main/golfscript.rb)**, with **[CJam](https://sourceforge.net/p/cjam/wiki/Home/)** second. Among non-golf stack languages, **[PostScript](https://en.wikipedia.org/wiki/PostScript)** is closest semantically and structurally, while **[FALSE](https://esolangs.org/wiki/FALSE)** is closest in raw lexical spirit.

- **GolfScript** (by Darren Smith, 2008 — per the copyright header in [`golfscript.rb`](https://github.com/darrenks/golfscript/blob/main/golfscript.rb)) shares Domus's computational core: stack-based left-to-right execution, `{ ... }` inert code blocks distinct from `[ ... ]` array collection, `:name` variable assignment, automatic execution of block-valued variables on lookup, `~` as bitwise-NOT-or-execute, bignum integers, byte-oriented strings, `#` comments, and dense single-character type-overloaded operators.
- **Domus is not a GolfScript clone.** It reworks GolfScript's lexer (uppercase commands vs. lowercase multi-char variables, `_5` negative literals), makes `:x` pop, adds scope chains with fresh local frames, adds real dictionaries, reassigns many punctuation operators (`?` becomes ternary, `.` becomes index, `,` becomes slice, `` ` `` becomes loop break), and adds an interactive/file I/O layer that GolfScript lacks.
- **CJam** (by aditsu, [described in its wiki as](https://sourceforge.net/p/cjam/wiki/Home/) "heavily inspired from GolfScript") shares specific Domus token choices: `?` for the ternary ([renamed from GolfScript's `if`](https://sourceforge.net/p/cjam/wiki/Differences%20from%20GolfScript/)), `w` for `while` (Domus uses uppercase `W` because uppercase letters are commands in Domus), and `'c` [character literals with no closing quote](https://sourceforge.net/p/cjam/wiki/Syntax/).
- **PostScript** shares `{...}` procedures that auto-run on lookup, `0..255` byte strings distinct from arrays, and dictionaries, and its [Game of Life programs](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#PostScript) have code shapes that closely resemble Domus's `life.dm`.
- **Forth** has conceptual terminal I/O cousins ([`key?`](https://forth-standard.org/standard/facility/KEYQ), [`page`](https://forth-standard.org/standard/facility/PAGE) ↔ Domus `K` and `G`), but [lacks `{...}` block literals](https://forth-standard.org/standard/core) and is strictly space-delimited.

---

## 2. Context: where Game of Life and golf-language benchmarks live

Comparing game programs across languages requires knowing where implementations are published and what tasks they solve:

- **[Rosetta Code's `Conway's Game of Life`](https://rosettacode.org/wiki/Conway%27s_Game_of_Life)** is primarily a chrestomathy of general-purpose, array, and classic languages. Its [task description](https://rosettacode.org/wiki/Conway%27s_Game_of_Life) is narrow:

  > "show the action of the blinker (three adjoining cells in a row all alive), over three generations, in a 3 by 3 grid." Boundaries beyond the grid are dead (non-toroidal).

  Stack/concatenative languages with sections on that page include [Forth](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Forth), [PostScript](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#PostScript), [RPL](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#RPL), [Quackery](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Quackery), and [Retro](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Retro); array/tacit languages include [APL](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#APL), [BQN](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#BQN), [J](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#J), and [Uiua](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Uiua). Pure code-golf languages such as GolfScript, CJam, Jelly, 05AB1E, Pyth, and Vyxal have no sections on that page — Rosetta Code's `Category:GolfScript` does not exist, and `Category:CJam` contains only two task solutions ([MediaWiki category query](https://rosettacode.org/w/api.php?action=query&list=categorymembers&cmtitle=Category:CJam&format=json)).

- **[Code Golf Stack Exchange (CGSE)](https://codegolf.stackexchange.com/)** is the main repository of golf-language programs. Its classic challenge [**Q3434, "Shortest Game of Life"**](https://codegolf.stackexchange.com/questions/3434/shortest-game-of-life) has a spec much closer to Domus's `life.dm` than Rosetta Code's blinker task: grid **≥20×20**, **torus** wrapping, user-supplied starting pattern, and **visible animation** showing each generation long enough to be seen. Even there, submission byte counts use very different rules and code pages (see §7).

- **[Esolangs wiki](https://esolangs.org/)** has per-language specification articles (e.g. [GolfScript](https://esolangs.org/wiki/GolfScript), [CJam](https://esolangs.org/wiki/CJam), [Burlesque](https://esolangs.org/wiki/Burlesque), [FALSE](https://esolangs.org/wiki/FALSE)) and a [`Category:Golfing languages`](https://esolangs.org/wiki/Category:Golfing_languages), but its [`Game of Life`](https://esolangs.org/wiki/Game_of_Life) article (to which `Conway's Game of Life` redirects) contains no language implementations.

---

## 3. Deep comparison: GolfScript vs. Domus (closest match)

### 3.1 Sources and interpreter sizes

- **Official documentation:** [Home](http://www.golfscript.com/golfscript/), [Tutorial](http://www.golfscript.com/golfscript/tutorial.html), [Syntax](http://www.golfscript.com/golfscript/syntax.html), [Built-ins](http://www.golfscript.com/golfscript/builtin.html), [Examples](http://www.golfscript.com/golfscript/examples.html).
- **Official interpreter source:** [`golfscript.rb`](https://github.com/darrenks/golfscript/blob/main/golfscript.rb) — **19,231 bytes, 756 lines of Ruby**, stdlib-only.
- **Domus interpreter:** [`domus.py`](../domus.py) — **4,480 bytes of Python** (~4.3× smaller), also stdlib-only.
- **Note on executing GolfScript examples below:** `golfscript.rb` targets Ruby 1.8 and emits strings such as `Stack<<x` for stack pushes, which Ruby 3.x parses as heredocs. The GolfScript outputs quoted in this section come from running `golfscript.rb` on Ruby 3.3 with only its generated-code push templates rewritten from `Stack<<...` to equivalent `Stack.push(...)` calls (no language-semantics changes), alongside official docs and source.

### 3.2 Interpreter-level correspondence

Exact lexer patterns from source:

- **GolfScript `golfscript.rb`:**
  - `IdentifierRx = /[a-zA-Z_][a-zA-Z0-9_]*/mn`
  - `NumRx = /-?[0-9]+/mn`
  - `CommentRx = /#[^\n\r]*/mn`
  - `TokenRx` alternates identifier, string (`'...'` raw or `"..."` escaped/interpolated), number, comment, or any single character (`.`).
- **Domus `domus.py` (`R`):** alternates whitespace, `#` comment, `"..."` string, `'x` char literal, `:name` (`:[a-z]+`), variable (`[a-z]+`), uppercase command (`[A-Z]`), integer (`\d+` or `_\d+`), two-character operators (`<=`, `>=`, `!=`, `==`, `<<`, `>>`), or any other non-whitespace character (`\S`).

| Mechanism | GolfScript (`golfscript.rb`) | Domus (`domus.py`) |
|---|---|---|
| Lexer delimiting | Identifiers merge letters of **any** case; operators/punctuation are single-char tokens. | Uppercase letters (`A–Z`) are single-char commands; lowercase letters (`[a-z]+`) are multi-char variable names. |
| Variables store | Flat global hash `$var_lookup` mapping names to Ruby instance variables `$_0`, `$_1`, ... | List of scope dicts `D` (`D[0]` = global); scope chain rebuilt per `callcl` |
| Assignment (`:x`) | Executes `var_name = Stack.last` — **does not pop** ([built-ins doc](http://www.golfscript.com/golfscript/builtin.html) and `Gblock#go`). | Pops top of stack (`v = p()`), updates nearest scope dict on `D` containing `name`, else creates in `D[-1]`. |
| Lookup of block variable | `Gblock#go` when variable value is a `Gblock` — **auto-executes** ([syntax doc](http://www.golfscript.com/golfscript/syntax.html)). | `callcl(F([v]+D[:i+1]))` — auto-executes with active scope chain `D[:i+1]` + 1 fresh local frame. |
| `~` | Bitwise NOT on ints; executes `Gblock` (`go`); compiles & executes `Gstring` source; unpacks `Garray` to elements ([built-ins doc](http://www.golfscript.com/golfscript/builtin.html)). | Bitwise NOT on non-blocks; executes blocks via `evb` in current scope chain `D` (no new local frame). |
| Ternary / `if` | `cond {then} {else} if` — lazy execution of chosen block (verified by execution: `1{10}{20}if` → `10`, `0{10}{20}if` → `20`). | `cond then else ?` — lazy execution of chosen block via `ex`/`evb` or push of plain value. |
| While loop | `while` with `{cond} {body} while` order (verified by execution — runs `cond` then `body`); `do` is post-test body-first. | `W` with `{cond} {body} W` order via `evb(a)` then `evb(b)`. |
| Strings internally | `class Gstring < Garray` — subclasses `Garray` storing byte codes (`a.unpack('C*')`, `pack('C*')` on output) with `ASCII-8BIT`; distinct type ID (`GStringId=2` vs `GArrayId=1`) and coercion via `gscoerce`. | `str` with Latin-1 codes `0..255`, immutable, **not** a `list`; `B` converts between `str` and list of byte ints. |
| Data types | Exactly 4 type IDs: `GIntId`, `GArrayId`, `GStringId`, `GBlockId`. **No dict/map type.** | Int, `str`, `list`, `dict` (`N` → `{}`), `C` block (`C` subclasses `list` internally, dispatched by exact `type(...) is C`). |
| I/O | Reads **all of stdin up front** (`STDIN.read`, or `LazyInput` on TTY); auto-prints stack at exit via `puts`; helpers `print`, `p` (predefined inspect+`puts`), `puts`, `n`. **No file I/O, key read, sleep, or clear-screen** ([tutorial](http://www.golfscript.com/golfscript/tutorial.html), [Esolangs](https://esolangs.org/wiki/GolfScript)). | Binary file/stdin/stdout `H`/`@` (`"-"` = stdin/stdout), `U` (print line), `V` (raw byte write), `K` (non-blocking key with arrow mapping & TTY cbreak restore), `G` (ANSI clear), `Z` (sleep ms), `Q` (exit). |

### 3.3 Side-by-side translations

Domus outputs below were run with `python3 domus.py -e`; GolfScript outputs were run with `golfscript.rb -q -n` (`-q` suppresses GolfScript's automatic end-of-program stack dump so only explicit prints appear, and `-n` disables string interpolation) under the Ruby 3 compatibility adjustment described in §3.1. GolfScript's `p` prints an inspected value plus newline; `` `puts `` converts a value to its GolfScript literal representation and prints it with a newline.

| Task | Domus | Domus output | GolfScript | GolfScript output |
|---|---|---|---|---|
| Named function | `{ 2 * } :dbl 5 dbl U` | `10` | `{2*}:dbl; 5 dbl p` | `10` |
| Map list | `[1 2 3]{2*}MU` | `[2, 4, 6]` | `[1 2 3]{2*}%p` | `[2 4 6]` |
| Ternary true | `1 10 20?U` | `10` | `1{10}{20}if p` | `10` |
| Ternary false | `0 10 20?U` | `20` | `0{10}{20}if p` | `20` |
| While loop printing `0 1 2` | `0:i {i 3<}{i U i):i} W` | `0`<br>`1`<br>`2` | `0:i {i 3<} {i `puts i):i ;} while` | `0`<br>`1`<br>`2` |
| Execute block immediately | `5 {2*} ~ U` | `10` | `5 {2*} ~` | `10` |
| Map integer range `0..n-1` | `5{2*}MU` | `[0, 2, 4, 6, 8]` | `5,{2*}%p` | `[0 2 4 6 8]` |
| Fold sum of `[1 2 3]` | `0 [1 2 3]{+}TU` | `6` | `[1 2 3]{+}*p` | `6` |
| Factorial of 5 via fold | `{:n n 1>{n n 1-fact*}{1}?}:fact 5 fact U` | `120` | `5,{1+}%{*}*p` | `120` |
| Substring index (`"l"` in `"hello"`) | `"hello" "l" F U` | `2` | `"hello""l"?p` | `2` |

*Spacing and stack notes for the GolfScript column:*
- `if` must be separated from a following identifier (`1{10}{20}if p` rather than `1{10}{20}ifp`), because `if` and `p` are both lowercase identifiers in GolfScript and merge into the unknown variable `ifp` if written without a space.
- Because GolfScript's `:` assignment leaves the assigned value on the stack (`Stack.last`), `i):i` leaves the incremented `i` on the stack (whereas Domus's `i ):i` is stack-neutral because `:i` pops). The `;` in the GolfScript `while` body drops that extra stack copy so the stack does not grow across iterations.

### 3.4 Seven key differences (and why Domus diverges)

1. **Uppercase commands vs lowercase variables (`argsL` splitting).**
   - In GolfScript, identifiers match `[a-zA-Z_][a-zA-Z0-9_]*` — case does not end an identifier. For example, `argsL` is **one identifier** (assigning `4:argsL` and evaluating `argsL` yields `4`).
   - In Domus, variables match `[a-z]+` and commands match `[A-Z]`. `argsL` unambiguously splits into variable `args` and length builtin `L` (`domus.L('16*w argsL')` → `16`, `*`, `w`, `args`, `L`). This allows `16*w`, `argsL`, and `showV` to run without spaces.

2. **`_5` instead of `-5` (eliminating `5-3` collision).**
   - GolfScript's number regex `-?[0-9]+` attaches a leading minus sign to digits. Concretely, in GolfScript `5-3` lexes as two integers `5` and `-3` (leaving `5-3` on the stack when printed by the default stack printer), whereas subtraction requires `5 3-` or `5 - 3`.
   - Domus uses `\d+` for unsigned literals and `_\d+` for negatives: `5-3` always lexes as `[5, '-', 3]` (subtraction), and negative literals use `_5`. Writing `-1` in Domus lexes subtraction `-` then `1` (stack underflow on an empty stack).

3. **Popping assignment and scope chains vs non-popping globals.**
   - GolfScript has a single global variable table and no local frames (`Gblock#go` executes block tokens directly against global `Stack` and global `$_N` variables).
   - Domus's `:x` pops, searches active scopes on `D`, and named function calls get a fresh local dict via `callcl` — giving real local variables that vanish on return. Domus has no escaping closures (non-escaping local blocks work while their defining frame is on `D`; see [`Paradigm.md`](Paradigm.md)).

4. **Reassigned punctuation glyphs (many differ despite shared surface).**
   The following behaviors are verified from `golfscript.rb` and live runs:

   | Glyph | Domus meaning | GolfScript meaning | GolfScript example → result |
   |---|---|---|---|
   | `?` | Ternary | Power on ints; index on array; find first matching item via block | `5 2?` → `25` |
   | `.` | Index (`container key .`) | Duplicate top of stack (`dup`) | `5 . +` → `10` |
   | `,` | Slice `start len ,` | Range `0..n-1` on int; length on array/string; filter on array+block | `3,` → `[0 1 2]`; `"abc",` → `3` |
   | `=` | Equality | Equality on non-int second operand; **array/string index** when second operand is int | `[1 2 3] 1 =` → `2`; `"abc" 0 =` → `97` (byte code) |
   | `%` | Modulo | Modulo; map over array (`arr {body} %`); every-nth; clean split | `[1 2 3]{2*}%` → `[2 4 6]` |
   | `` ` `` | Break innermost loop | Inspect / literal string representation (`ginspect`) | `` 10 ` `` → string `"10"` |
   | `$` | Over (copy second stack item) | Copy nth stack item (`n$`) or sort (`block $`) | — |
   | `@` | Write binary file / stdout | Rotate top 3 stack elements | — |
   | `Q` / `V` | Exit process / raw byte write | Print quickref help / print version banner | — |
   | `A`–`Z` (all uppercase) | Domus builtin commands (`M` map, `W` while, `T` for, `U` print, `L` length, ...) | **Ordinary variable names** (unbound by default — lookup is a no-op on stack) | In GolfScript `A` is a variable, not append |

   That last row is a major structural difference: **GolfScript has no `A–Z` builtin table.** Its builtins are punctuation operators plus a small set of lowercase words (`print`, `if`, `while`, `until`, `do`, `abs`, `rand`, `zip`, `base`, `and`, `or`, `xor`). Domus reserves all of `A–Z` for single-character commands — a design closer to CJam's use of letters as fixed lexical classes (though Domus flips CJam's case roles).

5. **Dictionaries and non-list byte strings.**
   - GolfScript has no dict type, and `Gstring` is a subclass of `Garray` (byte-code arrays with coercion rules).
   - Domus has real `dict` values (`N` creates `{}`, `P` inserts, `.` returns `0` for missing keys — used for counters/grids) and `str` as an immutable non-list type with `B` for exact conversion to/from byte-int lists. `src/lz.dm` uses `B` heavily to turn integer byte lists into binary-exact Latin-1 output strings.

6. **Interactive terminal and file I/O layer.**
   - GolfScript reads stdin up front (whole stream for pipes; `LazyInput` line reads for TTY), prints the stack at termination, and lacks file, non-blocking key, sleep, and clear-screen builtins ([Esolangs](https://esolangs.org/wiki/GolfScript) notes interactive input is impossible in GolfScript).
   - Domus's `K` (non-blocking read returning `""` when no key is pending, decoding arrow escape sequences to `w`/`a`/`s`/`d`, with automatic `termios` cbreak setup and `atexit` restoration), `G` (clear screen), `Z` (millisecond sleep), and `H`/`@` (binary file and pipe I/O) enable interactive event loops like `life.dm` and `snake.dm` that GolfScript cannot express.

7. **Error reporting on unbalanced braces.**
   - GolfScript's compiler issues warnings via `pwarn` on unmatched `{` or `}` and continues compiling.
   - Domus's parser `P` stops on `}` unconditionally; an unmatched top-level `}` silently truncates the remaining program (`1U } 2U` prints `1` and exits 0 — tracked as an open issue in [`ProjectStatus.md`](ProjectStatus.md)).

---

## 4. Second closest: CJam (operator-token influence)

CJam (author aditsu) is implemented in Java (`cjam-0.6.5.jar`). Facts below are cited from its official SourceForge wiki and its standard tutorial; Domus equivalents are cited from `domus.py` and `LANGUAGE.md`.

- **Sources:**
  - Official CJam wiki: [Home](https://sourceforge.net/p/cjam/wiki/Home/) · [Syntax](https://sourceforge.net/p/cjam/wiki/Syntax/) · [The stack](https://sourceforge.net/p/cjam/wiki/The%20stack/) · [Variables](https://sourceforge.net/p/cjam/wiki/Variables/) · [Operators](https://sourceforge.net/p/cjam/wiki/Operators/) · [Data types and literals](https://sourceforge.net/p/cjam/wiki/Data%20types%20and%20literals/) · [Differences from GolfScript](https://sourceforge.net/p/cjam/wiki/Differences%20from%20GolfScript/) · [Examples](https://sourceforge.net/p/cjam/wiki/Examples/)
  - Tutorial and release notes: [Sp3000's CJam tutorial `intro.rst`](https://github.com/Sp3000/CJam/blob/master/docs/intro.rst) and [0.6.5 release notes](https://github.com/Sp3000/CJam/blob/master/docs/0.6.5.rst).

### Verified documented behavior

- **Stack model and block auto-call:** [The stack](https://sourceforge.net/p/cjam/wiki/The%20stack/) states: *"Variables are also pushed on the stack, and executed if they are blocks."* — the same block-auto-execution rule as Domus and GolfScript.
- **`~` dual meaning:** Sp3000's [tutorial](https://github.com/Sp3000/CJam/blob/master/docs/intro.rst) shows `6 {7*} ~` producing `42` and notes `~` executes blocks and takes bitwise NOT on integers — identical to Domus's `~`.
- **Assignment `:<var>` does not pop:**
  - Sp3000's tutorial gives `{7*}:F 6 F` producing `{7*}42` and explains that assignment leaves the assigned block on the stack.
  - [Variables](https://sourceforge.net/p/cjam/wiki/Variables/) specifies **only 26 global variables `A`–`Z`**, pre-initialized (`A=10`, `B=11`, ..., `L=""`, `N=newline`, `P=π`, `S=" "`, `T=0`, `W=-1`, `X=1`, `Y=2`, `Z=3`).
  - Contrast with Domus: `:x` **pops**, names are multi-char `[a-z]+` (no `A=10` pre-initialization collisions), and local scope frames exist.
- **Lexing and character literals:**
  - [Syntax](https://sourceforge.net/p/cjam/wiki/Syntax/) states whitespace is usually unnecessary except around numeric literals, and [Differences from GolfScript](https://sourceforge.net/p/cjam/wiki/Differences%20from%20GolfScript/) notes adjacent letters are **parsed separately** rather than merged into identifiers.
  - Character literals are `'a` — **apostrophe plus one character, with no closing quote and no escapes** (`''` is an apostrophe character). Domus's `'x` literal syntax matches CJam's directly, with Domus adding backslash escapes (`'\n`, `'\0`, `'\\`) via `E` in `domus.py`.
  - Strings use `"..."` (only `\"` and `\\` escapes). Integers are bignums (Java `long` + `BigInteger` per [Data types](https://sourceforge.net/p/cjam/wiki/Data%20types%20and%20literals/)). Negative numbers use `-` (`-5`).
- **Control flow tokens shared with Domus:**
  - **`?` ternary:** [Differences from GolfScript](https://sourceforge.net/p/cjam/wiki/Differences%20from%20GolfScript/) explicitly states `The "if" operator is renamed to "?"`. Official [Examples](https://sourceforge.net/p/cjam/wiki/Examples/) shows `{4=}{;}?` — `cond {then} {else} ?` order, matching Domus's `?` order.
  - **`w` while loop:** [0.6.5 release notes](https://github.com/Sp3000/CJam/blob/master/docs/0.6.5.rst) state `w` "Takes two blocks -- a condition followed by a loop body -- and performs a while loop", i.e. `{cond}{body}w`. This matches Domus's `{cond} {body} W` (Domus uses uppercase `W` because uppercase is its builtin letter class).
  - Also `%` map, `*` fold/reduce, `/` each, `f` for/map-with-extra-parameter, `g`/`h` do-while loops ([Operators](https://sourceforge.net/p/cjam/wiki/Operators/)).
- **Data model and operator set:**
  - Strings are **arrays of Java `char`** with a separate `Character` type (`c`/`i`/`s` convert) — not `0..255` byte strings. Five types: Integer, Double, Character, Array, Block — no dict type ([Data types](https://sourceforge.net/p/cjam/wiki/Data%20types%20and%20literals/)).
  - Builtins are single-character punctuation/lowercase letters plus extensive two-character families (`e&`, `e|`, `e<`, `e>` under `e*`, and `mr`, `mq`, `md`, `m[` etc. under `m*`) — roughly **130+ operators** on [Operators](https://sourceforge.net/p/cjam/wiki/Operators/). Domus keeps almost everything single-character (55 entries in its `B` dict plus special-cased `:`/`:`-name handling).
- **I/O:**
  - Reads on demand via `l` (line), `r` (token), `q` (whole input); prints via `o` (raw), `p` (inspect + newline), or automatic stack printout at program end. No file I/O, non-blocking single-key read, sleep, or clear-screen builtins ([Operators](https://sourceforge.net/p/cjam/wiki/Operators/), [Differences](https://sourceforge.net/p/cjam/wiki/Differences%20from%20GolfScript/)).

**How GolfScript and CJam relate to Domus's design:**
- Domus shares **GolfScript's** conceptual `{...}`-vs-`[...]` and `:name` foundation, **CJam's** `?` ternary, `w`/`W` while loop, and `'c` character literal glyphs, and an **inversion of CJam's letter classes**: CJam assigns lowercase letters to operators and uppercase to variables; Domus assigns lowercase to variables and uppercase to commands (combining with GolfScript-style punctuation commands).
- Domus departs from both on non-popping assignment, global-only variables, strings, dicts, and terminal I/O.

---

## 5. PostScript, Forth, and Forth-family languages

### 5.1 PostScript — closest non-golf semantic relative

- **Sources:** [Rosetta Code PostScript Game of Life](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#PostScript), [Wikipedia: PostScript](https://en.wikipedia.org/wiki/PostScript), [Code Golf SE PostScript Life a/9353](https://codegolf.stackexchange.com/a/9353). Standard PostScript Language Reference (PLRM) semantics for operator/dictionary behavior.

**Rosetta Code listing** (1,220 characters including the `%!PS` and `%%EOF` header/footer lines, 675 non-whitespace characters, 49 lines):

```postscript
%!PS-Adobe-3.0
%%BoundingBox: 0 0 400 400

/size 400 def

realtime srand
/rand1 { rand 2147483647 div } def

/m { moveto } bind def
/l { rlineto} bind def
/drawboard {
        0 1 n 1 sub { /y exch def
        0 1 n 1 sub { /x exch def
                board x get y get 1 eq {
                        x c mul y c mul m
                        c 0 l 0 c l c neg 0 l
                        closepath fill
                } if
        } for } for
} def

/r1n { dup 0 lt { n add } if dup n ge { n sub } if } def
/neighbors { /y exch def /x exch def 0
        y 1 sub 1 y 1 add { r1n /y1 exch def
        x 1 sub 1 x 1 add { r1n /x1 exch def
                board x1 get y1 get add
        } for } for
        board x get y get sub
} def

/iter {
        /board
        [0 1 n 1 sub { /x exch def
        [0 1 n 1 sub { /y exch def
                x y neighbors
                board x get y get
                0 eq    { 3 eq {1}{0} ifelse }
                        { dup 2 eq exch 3 eq or {1}{0} ifelse } ifelse
        } for ]
        } for ] def
} def

/n 200 def
/initprob .15 def
/c size n div def
/board [ n {[ n { rand1 initprob le {1}{0} ifelse } repeat]} repeat ] def

1000 { drawboard showpage iter } repeat
%%EOF
```

A separate PostScript entry on Code Golf SE ([Q3434 answer a/9353](https://codegolf.stackexchange.com/a/9353)) implements **20×20 toroidal animated Life in 515–529 bytes**, reading the initial board from a file argument, looping indefinitely, waiting for Enter between frames, and rendering with PostScript graphics (`rectfill`/`setgray`).

**Structural parallels with Domus's `src/life.dm`:**
- `/r1n { dup 0 lt { n add } if dup n ge { n sub } if } def` is a `{ ... } def` procedure called by bare name (`r1n`) that auto-executes — the same pattern as Domus `{ ... } :cnt` called via `cnt`.
- `/y exch def /x exch def` pops stack arguments into named local bindings — analogous to Domus `:y :x`.
- Nested `0 1 n 1 sub { ... } for` loops summing `board x1 get y1 get add` and subtracting the center cell (`board x get y get sub`) closely mirror Domus's `cnt` (`g \ . c +` then `g k . -`).
- Nested `ifelse` (`0 eq { 3 eq {1}{0} ifelse } { dup 2 eq exch 3 eq or {1}{0} ifelse } ifelse`) expresses the same B3/S23 logic as Domus's boolean form `c 3 = c 2 = g k . & |`.

**Key differences:**

| Feature | PostScript | Domus |
|---|---|---|
| `{ ... }` vs `[ ... ]` | `{ ... }` = procedure object; `[ ... ]` = **executable array** (executes its contents and collects results into an array — semantically like Domus's `M` in brackets) | `{ ... }` = code block value; `[ ... ]` = literal list of values (does not execute contents) |
| Variables | `/name` pushes literal name; `/x val def` stores into current dict (`/x exch def` swaps and stores) | `:name` pops and stores into scope chain `D` |
| Conditional | `cond {then} {else} ifelse` | `cond then else ?` (plain values allowed in branches too) |
| Loops | `init inc limit {body} for`, `forall` (array/string), `repeat` (`1000 {body} repeat` ≈ Domus `1000 {body} T`) | `seq {body} T` where `seq` is integer `n` or list/string |
| Numbers | Bounded integers/reals (`2147483647` in example) — no bignum | Arbitrary-precision Python ints |
| Strings | Mutable byte strings `0..255` (`get`/`put`) — same code range as Domus, mutable (Domus strings immutable) | Immutable Latin-1 `str` `0..255` |
| Dictionaries | First-class (`<< >>`, `dict`, `put`, `get`, dynamic dictionary stack); missing key raises `undefined` | First-class (`N`, `P`, `.`); missing key returns `0` |
| Operators | Multi-letter words (`add`, `mul`, `div`, `exch`, `dup`, `pop`, `ifelse`), arithmetic-only `add`/`mul` | Single-char punctuation (`+ - * /`), overloaded across int/str/list |
| Lexing | Space-delimited names except structural delimiters `()[]{}<>/%`: `16{...}` self-delimits, but `16*w` lexes as one undefined name (`16 w mul` requires spaces around `w`) | Self-delimiting `A–Z` and punctuation (`16*w` works) |

Translations: Domus `{ 2 * } :dbl 5 dbl U` → `/dbl { 2 mul } def 5 dbl ==` (PostScript); Domus `cond then else ?` → `cond { then } { else } ifelse`.

### 5.2 Forth — terminal cousins, distant syntax

- **Sources:** [Rosetta Code Forth Game of Life](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Forth) (1,923 characters / 81 lines including sample-output comments inside the code block, 1,818 characters in the raw `<syntaxhighlight>` block), [Forth-2012 Core standard](https://forth-standard.org/standard/core), [`KEY`](https://forth-standard.org/standard/core/KEY), [`PAGE`](https://forth-standard.org/standard/facility/PAGE), [`S"`](https://forth-standard.org/standard/core/Sq).

Core excerpt from the Rosetta Code program:

```forth
 : rows    w * 2* ;
 create world size allot
 : foreachrow ( xt -- )
   size 0 do  I over execute  row +loop drop ;
 : show  ['] showrow foreachrow  cr ." Generation " gens @ . ;
 : life  begin gen 0 0 at-xy show key? until ;
```

Key contrasts:
- **No `{...}` block literal in standard Forth.** Functions are colon definitions (`: dbl 2 * ;`); `if ... else ... then` and `do ... loop` are compile-time words inside definitions. First-class executable code is referenced via execution tokens (`'` / `[']` + `execute`, as in `foreachrow ( xt -- )`).
- **Strictly space-delimited tokens:** `16*w` is one undefined word; `:` is its own word separated by space in `: dbl`.
- **Strings are `(c-addr u)` pairs:** `s" ..."` leaves an address and length on the stack ([Forth-2012 `S"`](https://forth-standard.org/standard/core/Sq)), not a single first-class string value.
- **Variables are memory cells** (`variable x`, `x @`, `x !`), not `:x` value bindings.
- **Terminal I/O parallels:** `key?` (non-blocking key availability check — used in `begin gen 0 0 at-xy show key? until` above), `at-xy`, `page` (clear screen), `ms` (sleep) parallel Domus's `K`, `G`, and `Z`.

Translations: Domus `{ 2 * } :dbl 5 dbl U` → `: dbl 2 * ; 5 dbl .`; Domus `cond then else ?` → `cond IF then ELSE else THEN` (inside a colon definition).

### 5.3 Other concatenative and Forth-family languages

- **RPL** ([Rosetta Code #RPL](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#RPL), [Wikipedia: RPL](https://en.wikipedia.org/wiki/RPL_(programming_language))):
  - RC entry is **486 characters / 23 lines** — the shortest of the Rosetta Code stack-language Life listings.
  - Uses `« ... »` for program objects (code) and `{ ... }` for **lists** — inverted relative to Domus (`{...}` code, `[...]` list). Programs stored under names (`'NEXTGEN' STO`) execute when the name is evaluated (similar to Domus block auto-call). Locals bound via `→ m n`; postfix conditional `IFTE` resembles Domus `?` (`cond then else IFTE`); loops `FOR ... NEXT`. Multi-letter space-separated commands (`DUP`, `STO`, `EVAL`, `PUT`) and calculator-specific matrix/list primitives (`∑LIST`, `RDM`, `AXL`). Bounded calculator integers.

- **Quackery** ([Rosetta Code #Quackery](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Quackery), [Category:Quackery](https://rosettacode.org/wiki/Category:Quackery), [GitHub repository](https://github.com/GordonCharlton/Quackery)):
  - Concatenative language compiled to nests on a hypothetical Quackery Engine (~48–50 KB Python 3 implementation, half Quackery code itself). Data and code are both **nests** written in `[ ... ]` ("Everything is code except when it is data") and executed explicitly with `do`. Numbers are bignums (Python `int`).
  - Has **no variables** — uses stack manipulation and nameable ancillary stacks instead; `[ ... ] is name` binds a definition without Domus-style auto-call. Space-delimited words. Combinators include `witheach` (iterates items like `T`), `times` (repeat `n` times), `if`/`iff` (conditional nest skipping), and `done` (early exit like Domus `` ` ``). The RC Life entry is 3,765 characters (136 lines) including turtle graphics and an inline Python `time.sleep` call.

- **Retro Forth** ([Rosetta Code #Retro](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Retro), [Category:Retro](https://rosettacode.org/wiki/Category:Retro)):
  - Modern Forth with **quotations** `[ ... ]` passed as first-class code arguments to combinators (`choose` for conditional selection ≈ Domus `?` with quoted branches, `times` / `times<with-index>` ≈ `T`, `bi@`, `dip`, `if;`). Space-delimited, `#` numeric sigils, vocabulary prefixes (`n:`, `s:`, `v:`). RC entry is 2,120 characters (70 lines).

- **Factor** ([Quotations](https://docs.factorcode.org/content/article-quotations.html), [Locals](https://docs.factorcode.org/content/article-locals.html), [Strings](https://docs.factorcode.org/content/article-strings.html), [Hashtables](https://docs.factorcode.org/content/article-hashtables.html)):
  - Concatenative language with **inverted brackets**: `[ ... ]` = quotation (code value), `{ ... }` = array literal (data). Quotations do not auto-execute on variable lookup — combinators (`call`, `if`, `each`, `map`, `bi`, `tri`) execute them. Lexical locals (`::`, `[let`) support **full closures** (both downward and upward) — opposite to Domus's non-capturing blocks. Strings are mutable sequences of Unicode code points (`0..2097152`); bignums and hashtables supported; space-delimited words; large self-hosting optimizing compiler.

- **Joy** ([Wikipedia: Joy](https://en.wikipedia.org/wiki/Joy_(programming_language)), [Category:Joy](https://rosettacode.org/wiki/Category:Joy)):
  - Purely functional concatenative language based on function composition. `[ ... ]` is used for **both** lists and quoted programs — a single bracket delimiter for code and data, unlike Domus's `{...}`/`[...]` separation. Combinators (`i`, `dip`, `if`, `map`, `each`) execute quotations; **no variables** (`DEFINE name == ... .` binds definitions). Space-delimited, bignum support.

- **FALSE** ([Esolangs: FALSE](https://esolangs.org/wiki/FALSE)) — minimalist 1993 stack language:
  - Designed by Wouter van Oortmerssen to maximize power for a minimal compiler size: original compiler was **1,024 bytes of 68000 assembly**.
  - Lexical resemblance to Domus: self-delimiting single-character commands (whitespace ignored except between integers), `'c` character-code literal, lowercase `a-z` variables with `:` store, `~` bitwise NOT, `?` conditional (`condition[true]?`), while loop `[condition][body]#`. Negatives use a postfix underscore (`123_` — same underscore glyph as Domus's prefix `_123`).
  - Deep differences: lambdas use `[ ... ]` (executed explicitly with `!`, `?`, or `#`, never auto-called by name; variables are fetched with `a;` rather than `a`), only **26 scalar 32-bit integer variables** (no bignums, lists, dicts, or string values — `"..."` prints directly to stdout and `{...}` is a comment!). Translation of `{2*}:dbl 5 dbl` → `[2*]a: 5a;! .`

- **Underload** ([Esolangs: Underload](https://esolangs.org/wiki/Underload)) — minimal-core contrast:
  - Stack-based concatenative esolang (ais523, 2006) with ~8 commands (`~`, `:`, `!`, `*`, `(`, `)`, `a`, `^`, `S`) in which **every stack element is a string/program**. `^` splices a stack element into the program stream for execution (sole control flow). Numerals are Church-encoded strings (`:*` = 2). Turing-complete with tiny bases (down to 2 commands per Esolangs proofs).
  - Shares self-delimiting punctuation and interpreter minimalism with Domus, but has none of Domus's numeric, list, dict, or string data types — an extreme of minimalism rather than a general-purpose language.

---

## 6. Modern and array golf languages

Many of these languages produce shorter standalone numeric/matrix programs than Domus, but diverge on stack model, blocks, variables, encoding, and interpreter size.

| Language | Execution model | Blocks / functions | Variables | Lexing & strings | Interpreter & builtins | Sources |
|---|---|---|---|---|---|---|
| **05AB1E** | Stack-based ("05AB1E uses a stack memory model", implicit top-of-stack output) | No `{...}` block values; delimiter loops `F...}` and vectorized map commands (`ε`, `€`, `δ`) | Registers/global array (`©` store, `®` load, `ˆ`/`¯` global array), no `:name` named variables | UTF-8 by default (optional `-c` for custom "05AB1E encoding"); 1-char and multi-byte Unicode/digraph commands; unterminated strings auto-completed; string compression | Elixir implementation; ~22 KB command reference (`docs/info.txt`), large task-specific catalog | [README](https://github.com/Adriandmen/05AB1E/blob/master/README.md), [`docs/info.txt`](https://github.com/Adriandmen/05AB1E/blob/master/docs/info.txt), [wiki commands](https://github.com/Adriandmen/05AB1E/wiki/Commands) |
| **Vyxal** | Stack-based | Lambda structures (`λ ... ;` lambdas and `ƛ ... ;` map lambdas in v2); `{...}` used for loop structure rather than first-class block values | Named variable access in v2 uses arrow sigils (e.g. `→` store style; exact spelling depends on v2/v3 version) | Custom Vyxal code page, Unicode glyph commands, compressed strings, large builtin catalog | v2 implemented in Python, v3 in Scala (`version-3` default branch) | [GitHub `Vyxal/Vyxal`](https://github.com/Vyxal/Vyxal), [v3 docs tree](https://github.com/Vyxal/Vyxal/tree/version-3/documentation), [v2 docs site](https://vyxal.github.io/) |
| **Jelly** | Tacit **link/chain** composition (implicit argument passing, not a user-visible data stack) | Links and quick modifiers (`€`, `Ð...`); no inert `{...}` block literal | **No named user variables** | Custom Jelly single-byte code page (1 byte ↔ Unicode glyph), packed strings `“...”` | Python, large builtin glyph set | [`cairdcoinheringaahing/jellylanguage`](https://github.com/cairdcoinheringaahing/jellylanguage), [`jelly/interpreter.py`](https://github.com/cairdcoinheringaahing/jellylanguage/blob/master/jelly/interpreter.py) |
| **Pyth** | Prefix, fixed-arity expression tree (Lisp-like), not concatenative | Prefix lambda/function forms (`L`, `M`), not stack blocks | Single-letter variables (`Q` implicit input) | Packed strings / dictionary compression; dense prefix ASCII | Python | [`isaacg1/pyth`](https://github.com/isaacg1/pyth), [docs](https://github.com/isaacg1/pyth/tree/master/docs) |
| **K (ngn/k / q)** | Array / tacit expression language (no scalar data stack) | `{ ... }` **is** a function literal with implicit parameters `x`, `y`, `z` — immediately a function of up to 3 arguments, not an inert block value on a stack | `x:val` assignment (`:` glyph shared with Domus, semantics different) | Dense ASCII array symbols | Array interpreter tradition (C or K) | [kx q reference](https://code.kx.com/q/) |
| **BQN** | Array / tacit | `{ ... }` is a function body with implicit argument `𝕩` / `𝕨` and `←` local binding — look-alike braces, array-function semantics | `←` binding | Unicode glyphs (`𝕩`, `∘`, `⊏`, `¯`), rank/shape primitives | Multiple implementations (CBQN in C, self-hosted JS/BQN) | [BQN docs](https://mlochbaum.github.io/BQN/doc/), [GitHub `mlochbaum/BQN`](https://github.com/mlochbaum/BQN) |
| **Uiua** | Stack-based in machine model, **array-first and right-to-left** (see below), tacit modifiers | No `{...}` value blocks; `(...)` grouping and tacit modifiers (`⊸`, `⟜`, `⊙`, `≡` each, `⍥` repeat) | Bindings `Name ← ...` | Unicode glyphs, array brackets `[...]` evaluate right-to-left | Rust, full application runtime | [uiua-lang/uiua](https://github.com/uiua-lang/uiua), [uiua.org docs](https://uiua.org/docs/) |

### Note on Uiua's evaluation direction

Although Uiua is stack-based, its official tutorial states explicitly that **Uiua code runs right-to-left**:
- [`site/text/other_tutorial/code_tactility.md`](https://github.com/uiua-lang/uiua/blob/main/site/text/other_tutorial/code_tactility.md): *"Uiua running code right-to-left..."*
- [`site/text/tutorial/Arrays.md`](https://github.com/uiua-lang/uiua/blob/main/site/text/tutorial/Arrays.md): *"The code between the brackets runs from right to left as it normally would."*

That makes Uiua's token order **opposite** to Domus's left-to-right concatenative execution, and its blocks are `(...)` function groupings over rank-polymorphic arrays rather than `{...}` data blocks.

---

## 7. Real Game of Life, Snake, and LZ77 programs

### 7.1 Game of Life entries and sizes

Byte counts below are **author-reported** on the linked pages except Rosetta Code character counts, which count the code text on the cited page. **Task specs and encodings differ substantially between rows** — treat cross-row byte comparisons with care.

| Language | Size | Source link | Task spec & encoding notes | Code excerpt |
|---|---:|---|---|---|
| **Stencil** | **6 bytes** (4 code chars + flags) | [CGSE a/149976](https://codegolf.stackexchange.com/a/149976) | CGSE Q3434 torus Life (`≥20×20`, animated, user input) — achieves 6 bytes using **built-in Life/neighborhood primitives** (`3∊me` plus `∊nlist` and Torus flags) | `3∊me` |
| **J** | **39 chars** | [CGSE a/12733](https://codegolf.stackexchange.com/a/12733) | CGSE Q3434: **grid ≥20×20, torus wrap, user-supplied starting pattern, visible animation** — close to Domus's Life spec (Domus adds seeded RNG and a headless CLI mode) | `l=:[:+/(3 4=/[:+/(,/,"0/~i:1)\|.])*.1,:]` |
| **J** (2nd) | **45 chars** | [CGSE a/11936](https://codegolf.stackexchange.com/a/11936) | Same Q3434 torus animated spec (J tacit array code — not GolfScript despite parentheses) | `(]+.&(3&=)+)+/((4&{.,(_4&{.))(>,{,~<i:1))&\|.` |
| **x86 asm (DOS)** | **32 bytes** | [CGSE a/204279](https://codegolf.stackexchange.com/a/204279) | CGSE Q3434 torus animated spec, writes directly to VGA video memory | raw machine code |
| **APL (GNU APL)** | 1-line function | [Rosetta Code #APL](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#APL) | Computes one generation of a matrix (driver loop calls it repeatedly); Rosetta task is 3×3 dead-border blinker | `Life←{↑↑1 ⍵∨.∧3 4=+/,¯1 0 1∘.⊖¯1 0 1∘.⌽⊂⍵}` |
| **APL (Dyalog Extended)** | **26 B** / **34 B** | [a/216575](https://codegolf.stackexchange.com/a/216575), [a/215761](https://codegolf.stackexchange.com/a/215761) | Still-life classification on infinite grid (26B) or configurable B/S rule (34B). Batch analysis, no animation or keyboard loop; byte counts in Dyalog SBCS codepage | array stencil reductions |
| **PostScript** | **515–529 B** | [CGSE a/9353](https://codegolf.stackexchange.com/a/9353) | CGSE Q3434: **20×20 torus**, initial board read from file argument, infinite loop with Enter pause between frames, PostScript graphics (`rectfill`/`setgray`) | `/F{dup 0 lt{n add}if dup n ge{n sub}if}` etc. |
| **PostScript** | **1,220 chars** | [Rosetta Code #PostScript](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#PostScript) | Random init, 200×200 torus (`r1n` wrap), vector graphics `fill`/`showpage`, 1,000 frames | full listing in §5.1 |
| **BQN** | ~9 lines | [Rosetta Code #BQN](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#BQN) | Fixed 3×3 blinker for 3 generations; renders 0/1 to `"."`/`"#"` via `(<".#") ⊏¨˜` (same `#`/`.` character convention as Domus) | `Life←{ r←... s←∨´ ... }` (rank-shift array ops) |
| **Uiua** | 4 lines | [Rosetta Code #Uiua](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Uiua) | Includes **random initial grid and animation/repetition** (`⁅×0.6 ≡₀⋅⚂ ↯⟜⊚ 50` random init) — closest task *spec* to Domus's Life among Rosetta Code entries, but Unicode array output | `Life ← ↥⊙↧∩=3⊃⋅∘⊙∘2⊸˜-/+≡↻♭₂-1⇡3_3⊸¤` |
| **Wortel** | 443 chars (first solution) | [Rosetta Code #Wortel](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Wortel) | Fixed **5×5** blinker (non-toroidal, padded via `@rep`); `@let`/`@sum` functional block syntax (compiles to JavaScript), 205 of 443 chars are spaces; no terminal I/O | `@let { life &m ~!* m &[a y] ... }` |
| **Jelly** | **38 B** (SBCS) | [CGSE a/162058](https://codegolf.stackexchange.com/a/162058) (Q162054) | Computes a Life transition on a 2D 0/1 matrix (batch input/output, no animation or keyboard loop); bytes in Jelly's custom 1-byte code page, not UTF-8 | `z0j@€0,0µ⁺ṡ3Z€ṡ€3S€€⁺Ḥ L€ḣ@"Ç+e€€7,9,6` |
| **Jelly** | **25 B** (SBCS) | [CGSE a/77959](https://codegolf.stackexchange.com/a/77959) (Q77745) | Input matrix ≤15×15 torus, count generations until **stability** (batch return value, not animated display) | `ṙ-r1¤SZµ⁺_\\|=3` and `ÇÐĿ-LiṪÇ$$?` |
| **05AB1E** | **43 B** | [CGSE a/216161](https://codegolf.stackexchange.com/a/216161) (Q216087) | Classify whether a configuration is a "still-life" on an infinite grid (batch). Author's comment: *"matrix challenges aren't really 05AB1E's strong suit"* | `8Fø¾δ.ø}©4FÐ2Fø¾δ.ø}2F€ü3ø}OO·α567såD®Qˆ}¯Ù` |
| **Pyth** | **63 B** | [CGSE a/136028](https://codegolf.stackexchange.com/a/136028) | Searches for Life starting pattern producing the most newborns — a Life-related search, not a general Life simulator | `M}3-BGHeSm+F.n<VVM...` |
| **Charcoal** | **90 B** / **65 B** | [a/216100](https://codegolf.stackexchange.com/a/216100), [a/235897](https://codegolf.stackexchange.com/a/235897) | Still-life detector (90B) and 4-8-8 tiling Life (65B); ASCII-art/grid output | — |
| **brainfuck** | **715 bytes** | [CGSE a/233347](https://codegolf.stackexchange.com/a/233347) | CGSE Q3434 torus animated spec — shows the cost of implementing from minimal primitives | — |
| **GolfScript / CJam / Burlesque / Stax** | No listings cited here | — | No Game of Life entry with a verifiable byte count was located on Rosetta Code, Esolangs, or Code Golf SE for these four. [GolfScript's official examples page](http://www.golfscript.com/golfscript/examples.html) lists comparable general-purpose demos: **21-byte** Grid Computing, **29-byte** 1,000 digits of π, **77-byte** Sudoku solver | — |
| **Domus** | **253 bytes** (plain ASCII) | [`../life.dm`](../life.dm), [`../src/life.dm`](../src/life.dm) | 20×16 torus, seeded RNG (`args[1]` or default `42` via Python `random`), `#` live / `.` dead, **both** interactive animation (`q` quits) **and** deterministic headless CLI (`life.dm N SEED`) | `step` block from `src/life.dm` (below) |

### 7.2 Code-shape comparison on the Life step

Domus's `step` definition from [`src/life.dm`](../src/life.dm):

```text
{ n { :k k w % k w / cnt g k . - :c c 3 = c 2 = g k . & | } M } :step
```

PostScript's `/neighbors` and cell transition rule from [Rosetta Code](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#PostScript):

```postscript
/neighbors { /y exch def /x exch def 0
  y 1 sub 1 y 1 add { r1n /y1 exch def
  x 1 sub 1 x 1 add { r1n /x1 exch def
      board x1 get y1 get add
  } for } for
  board x get y get sub
} def
... board x get y get
    0 eq    { 3 eq {1}{0} ifelse }
            { dup 2 eq exch 3 eq or {1}{0} ifelse } ifelse
```

Why **PostScript's code structure is the closest among the languages with published Life listings**:
- Both factor logic into named `{...}` helpers stored by name (`{...} def` vs `} :cnt`) and invoked by bare name.
- Both iterate indices explicitly on a stack and bind loop indices to local names from the stack (`/x exch def` vs `:x`).
- Both compute neighborhood sums by explicit element indexing and addition (`board ... get ... get add` vs `g \ . c +`) rather than array-language stencil/rotation built-ins (`APL` `∘.⊖`/`⌽`, `J` `|.`, `Jelly` `ṡ3`).
- Domus's version is much shorter because operators are single characters (`=`, `&`, `|`, `.`, `+`), booleans are integers, `M` maps a block directly over `0..n-1` without an init/inc/limit header, and rendering uses ANSI text rather than vector graphics.

Array/tacit entries (APL's one-liner, J's 39 characters, Jelly's 25/38 bytes) achieve their compactness through **matrix shift/rotate/zip built-ins** and, for Jelly/Dyalog, **custom single-byte code pages**. That is a different mechanism from Domus's scalar stack and loops, and it depends on a much larger host interpreter.

### 7.3 Quantitative code-text characteristics

Character-level texture of Domus's shipped programs compared with cited Life listings:

- **Domus `life.dm`:** **253 bytes, 19 spaces (7.5% whitespace)** in one line; across Domus's three `.dm` programs (`life.dm`, `snake.dm`, `lz.dm`), punctuation/operators account for roughly **40–47%** of characters and **~79–89%** of lexer tokens are single characters.
- **Rosetta Code Wortel Life (first solution):** 443 characters with **205 spaces (~46% whitespace)**.
- **Rosetta Code Forth and PostScript:** multi-letter words (`exch`, `ifelse`, `repeat`, `forall`) and high space/newline counts (`PostScript` entry is 1,220 characters with 675 non-whitespace).
- **Jelly / 05AB1E submissions:** near-zero spaces — similarly dense to Domus, but relying on a **non-ASCII code page** and packed literals rather than plain ASCII self-delimiting tokens.

Domus's source sits quantitatively in the golf-language density range while remaining **plain ASCII without packing or custom codepages**.

### 7.4 Snake and LZ77 comparisons

**Snake** — Domus's [`snake.dm`](../snake.dm) (**441 bytes**) implements a 24×16 board, wall and self collisions, food `*` growth and scoring, food spawning off-body, opposite-turn rejection, interactive **WASD and arrow keys** (`q` quit, 120 ms frames, `GAME OVER`), and a deterministic **headless mode** (`snake.dm MOVES SEED` printing `score=... alive=...` and the 24×16 grid). Verified by 2,990 differential cases and a PTY test ([`../tests/test_snake.py`](../tests/test_snake.py)).

Comparable community Snake submissions:

- **APL (dzaima/APL) — 233 bytes** ([CGSE a/216105](https://codegolf.stackexchange.com/a/216105), [Q7241](https://codegolf.stackexchange.com/questions/7241)): the smallest golf-language Snake found. Uses the external **Processing GUI library** (`P5.draw`, `P5.kp`) for rendering and key events, WASD only — no arrow-key support, seeded RNG, `q` terminal quit, or deterministic headless text output.
- **JavaScript — 512 bytes** ([CGSE a/4518](https://codegolf.stackexchange.com/a/4518), [Q4480](https://codegolf.stackexchange.com/questions/4480)): uses browser DOM rendering and `setTimeout`/`onkeydown` — depends on a browser runtime and has no deterministic headless mode.
- Other Q4480/Q7241 entries include 8086 assembly (390 bytes, [a/4548](https://codegolf.stackexchange.com/a/4548)), Bash (~507–578 chars), Ruby (316 B), Python 2 (816 B), and Java (2,239 B). None of the pure golf languages covered here had a full comparable Snake entry on those questions.

**LZ77** — Domus's [`lz.dm`](../lz.dm) (**335 bytes**) contains both compressor and decompressor, is binary-exact across all 256 byte values (4050-byte look-back window, match lengths 4–19, NUL escaping), and passes 65 round-trip tests ([`../tests/test_lz.py`](../tests/test_lz.py)). Code Golf SE and Esolangs searches for `LZ77` return no standard two-way LZ77 code-golf challenge or listing, so there is no direct community golf benchmark for that task.

### Takeaway on program sizes

Domus's Life (253 B), Snake (441 B), and LZ77 (335 B) look larger than highly specialized array/golf entries (like J's 39-character Life or Stencil's 6-byte builtin solution) only if task specs and host runtimes are ignored. Once you account for Domus's combined interactive + headless specs, plain-ASCII encoding, lack of built-in Life/compression or external GUI libraries, and a **4,480-byte interpreter** included in the size budget, Domus's total package is a much more demanding constraint.

---

## 8. Similarity ranking (10-axis rubric)

The scores below are a **subjective analytical rubric** for how closely each language's design resembles Domus's — **not** a measure of language quality, popularity, or golfing strength.

### Rubric (0–5 per axis; higher = closer to Domus's design)

| # | Axis | What a 5 means |
|---:|---|---|
| 1 | **Computational model** | Left-to-right concatenative stack machine, no precedence, single scalar data stack |
| 2 | **Blocks as first-class code** | `{...}` literal pushes an inert code value distinct from `[...]` list/array |
| 3 | **Variables & scoping** | `:x` assignment syntax, named multi-char variables, block auto-call on lookup, local frames + current-scope `~` |
| 4 | **Tokenization / lexing** | Self-delimiting single-char commands + multi-char variables, minimal spaces, non-colliding negative literals, `#` comments, plain ASCII |
| 5 | **Control flow & HOFs** | `cond then else ?` ternary, `{cond}{body}` while, item-pushing loop over `0..n-1` or sequence, map returning list, loop break |
| 6 | **Data model** | Bignum ints, mutable lists **and** mutable dicts built-in, strings as a type distinct from lists |
| 7 | **String / byte model** | Byte strings of `0..255` (binary-exact Latin-1), non-list string type, byte conversion and ord/chr |
| 8 | **Operator notation** | Dense single-char operators overloaded by type (`~`, `*`, `/`), few digraph families, no built-in task-specific shortcuts |
| 9 | **I/O & interactive terminal** | Built-in binary file/stdin/stdout, non-blocking key read, clear screen, sleep — enough for interactive games without external libraries |
| 10 | **Golf philosophy & interpreter minimalism** | Very small interpreter in a high-level language, small general-purpose core, plain ASCII source (no compression or codepage reliance) |

### Scores

| Rank | Language | 1 Model | 2 Blocks | 3 Vars | 4 Lex | 5 Ctrl | 6 Data | 7 Str | 8 Ops | 9 I/O | 10 Min | **Total /50** |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **GolfScript** | 5 | 5 | 4 | 4 | 4 | 3 | 4 | 5 | 1 | 4 | **39** |
| 2 | **CJam** | 5 | 5 | 3 | 4 | 4 | 2 | 2 | 4 | 2 | 3 | **34** |
| 3 | **PostScript** | 5 | 4 | 3 | 2 | 3 | 3 | 5 | 2 | 2 | 2 | **31** |
| 4 | **FALSE** | 5 | 3 | 2 | 4 | 3 | 1 | 1 | 5 | 1 | 5 | **30** |
| 5 | **Burlesque** | 5 | 3 | 2 | 2 | 3 | 3 | 2 | 2 | 1 | 2 | **25** |
| 6 | **Factor** | 5 | 3 | 1 | 1 | 4 | 4 | 1 | 2 | 2 | 1 | **24** |
| 7 | **RPL** | 5 | 3 | 3 | 1 | 2 | 2 | 2 | 2 | 1 | 1 | **22** |
| 8 | **Forth** | 5 | 1 | 2 | 1 | 2 | 1 | 1 | 2 | 4 | 2 | **21** |
| 9 | **05AB1E** | 5 | 1 | 1 | 2 | 2 | 3 | 2 | 2 | 1 | 1 | **20** |
| 9 | **K** | 2 | 2 | 1 | 1 | 2 | 3 | 2 | 3 | 1 | 3 | **20** |
| 11 | **Vyxal** | 5 | 2 | 2 | 1 | 2 | 2 | 2 | 1 | 1 | 1 | **19** |
| 11 | **Wortel** | 2 | 3 | 2 | 2 | 3 | 3 | 1 | 2 | 0 | 1 | **19** |
| 13 | **Uiua** | 2 | 1 | 1 | 1 | 3 | 3 | 2 | 2 | 2 | 1 | **18** |
| 14 | **Pyth** | 1 | 2 | 1 | 1 | 2 | 3 | 1 | 1 | 1 | 1 | **14** |
| 15 | **Jelly** | 2 | 1 | 0 | 1 | 2 | 3 | 1 | 1 | 1 | 1 | **13** |

*(Indicative totals for additional languages from the same rubric: Quackery ~20, Retro Forth ~19, Stax ~20, gs2 ~19, APL/J ~15–16, BQN ~14, Nibbles ~12.)*

### Rationale for key axis scores

- **GolfScript (39):**
  - Model 5, Blocks 5 (`{...}` blocks vs `[...]` arrays).
  - Variables **4**: identical `:x` glyph and block-auto-call on lookup, but assignment doesn't pop and variables are global only (no local frames).
  - Lexing **4**: spaceless punctuation and multi-char identifiers, but letters of any case merge (`argsL` is one variable), `-` negatives collide with subtraction (`5-3`), and uppercase letters are variables rather than commands.
  - Control **4**: `if` and `while` have Domus's exact branch/block order and `%` maps, `/` iterates, `*` folds — but names and forms differ (`if` not `?`, `while` not `W`, no direct `n {body}` loop over `0..n-1`, `` ` `` is inspect not break).
  - Data **3**: bignums, arrays, strings, blocks — **no dicts**.
  - Strings **4**: `0..255` byte contents via `unpack('C*')`, but `Gstring` subclasses `Garray` rather than being a non-list type.
  - Operators **5**; I/O **1** (upfront stdin, end-of-program stack printout, no files/keys/sleep); Minimalism **4** (single 19 KB Ruby file with ~45–50 primitives and no Life/compression shortcuts, though larger than Domus's 4.48 KB).
- **CJam (34):** strong on `?` ternary, `w` while, `'c` char literals, `{}` blocks, `~` overloading, and auto-call; held back by 26 global pre-initialized uppercase variables, non-popping `:A`, `char`-array strings, no dicts, and ~130+ operators including `e*`/`m*` digraph families and a Java runtime.
- **PostScript (31):** highest score on strings (5: `0..255` byte strings) and strong procedure semantics; penalized for space-delimited multi-letter operators (2 on lexing, 2 on operators) and bounded ints/no keyboard loop.
- **FALSE (30):** high on lexing spirit (`'c`, single-char commands, `:` store) and compiler minimalism (1,024-byte original compiler), penalized hard on data model (1) because it lacks lists, dicts, bignums, and string values.
- **Burlesque** ([BLSQ.md manual](https://github.com/FMNSSun/Burlesque/blob/master/docs/BLSQ.md), [TUTORIAL.md](https://github.com/FMNSSun/Burlesque/blob/master/TUTORIAL.md)) **(25):** stack-based with `{...}` blocks, but `{...}` serves as both list and block (no separate list literal; `(cmd)` quotes single instructions), arithmetic uses 2-char type-specific operators (`?+`, `.+`, `.*`), `ie` IfElse takes `{then}{else}cond` (condition on top), `w!` while takes `{body}{pred}` (body first), variables live in a single global Map via `%name=value` syntax, and its interpreter is ~176 KB of Haskell with ~123 builtins (no built-in Game of Life).
- **Uiua (18):** stack-based runtime, but **right-to-left** evaluation on rank-polymorphic arrays with Unicode modifiers and `(...)` groups instead of `{...}` blocks — hence model 2 and blocks 1.

---

## 9. Synthesis: Domus's design lineage

```text
              GolfScript (2008, Darren Smith)
        Core stack model, {…} blocks vs […] arrays,
        :name assignment glyph, block auto-call on lookup,
        ~ overload, bignum, byte-ish strings, # comments
                        │
       ┌────────────────┼───────────────────────┐
       │                │                       │
   CJam (tokens)   PostScript (semantics)   Forth (terminal & minimalism)
   ? ternary       {…} procedures, dicts,   key?, page, ms (terminal loop),
   w / W while     0..255 byte strings,     small self-contained interpreter
   'c char lits    stack grid loops         (FALSE also shares 1 KB ethos)
                        │
                        ▼
                    DOMUS
   Retains GolfScript's compact core, but re-engineers:
   • Uppercase A–Z + punctuation = self-delimiting commands; [a-z]+ = variables
   • _5 negative literals (eliminates GolfScript 5-3 collision)
   • Popping :x assignment + scope chain D with fresh local frames
     (named lookup = D[:i+1]+local; ~ / M / T / W = current D via evb)
   • Real dicts (missing key → 0) and str as non-list Latin-1 byte strings (B)
   • Reassigned compact glyphs (?, ., ,, `, $, Q, V) chosen for brevity
   • Built-in binary file/stdin/stdout, non-blocking keys (K, arrow mapping),
     clear screen (G), sleep (Z) — inside a 4,480-byte stdlib Python interpreter
```

> **Summary:** Domus is GolfScript's compact concatenative core, cross-bred with CJam's ternary/character token choices and PostScript's byte strings and procedure style, extended with local scopes, dictionaries, and an interactive terminal layer — and golfed down into 4.5 KB of Python so that full interactive games and binary compression fit into 253, 441, and 335 bytes.
