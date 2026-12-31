# Domus Compared with Code-Golf and Concatenative Languages

> **Scope:** Cross-language comparison of Domus with code-golf languages and related stack/array languages, starting from Rosetta Code's Game of Life task as suggested during our analysis. Incorporates four delegated subagent research reports (verified against primary docs, interpreter sources, MediaWiki APIs, and Stack Exchange APIs) plus the lead agent's live GolfScript runs.
> **Analyzed Domus version:** git commit `8f26ff4` (`life.dm` = 253 B, `snake.dm` = 441 B, `lz.dm` = 335 B, `domus.py` = 4,480 B).

---

## 1. Executive summary

**Most similar code-golf language to Domus: GolfScript**, with **CJam** second. Among non-golf stack languages, **PostScript** is closest semantically and structurally, while **FALSE** is closest in raw lexical spirit.

- **GolfScript (by Darren Smith, 2008)** shares Domus's computational core: stack-based left-to-right execution, `{ ... }` inert code blocks distinct from `[ ... ]` array collection, `:name` variable assignment, automatic execution of block-valued variables on lookup, `~` as bitwise-NOT-or-execute, bignum integers, byte-oriented strings, `#` comments, and dense single-character type-overloaded operators.
- **Domus is not a GolfScript clone.** It reworks GolfScript's lexer (uppercase commands vs. lowercase multi-char variables, `_5` negative literals), makes `:x` pop, adds scope chains with fresh local frames, adds real dictionaries, reassigns many punctuation operators (`?` becomes ternary, `.` becomes index, `,` becomes slice, `` ` `` becomes loop break), and adds an interactive/file I/O layer that GolfScript lacks.
- **CJam** (by aditsu, "heavily inspired from GolfScript") appears to influence specific Domus token choices: `?` for the ternary (`if` in GolfScript renamed to `?` in CJam), `w` for `while` (Domus uses uppercase `W` because uppercase letters are commands in Domus), and `'c` character literals with no closing quote.
- **PostScript** contributes conceptual ancestry (`{...}` procedures that auto-run on lookup, `0..255` byte strings distinct from arrays, dictionaries) and produces **actual Game of Life programs whose code shape most resembles Domus's**.
- **Forth** has conceptual terminal I/O cousins (`key?`, `page`, `ms` ↔ Domus `K`, `G`, `Z`), but lacks `{...}` block literals entirely and is strictly space-delimited.
- Starting from [Rosetta Code's Game of Life](https://rosettacode.org/wiki/Conway%27s_Game_of_Life) page alone is misleading for code-golf research because **Rosetta Code has almost no GolfScript, CJam, Jelly, 05AB1E, Pyth, or Vyxal content**. Modern and classic golf languages live primarily on **Code Golf Stack Exchange**.

---

## 2. What Rosetta Code's Game of Life page actually contains

Starting point requested in our analysis: there is no Rosetta Code page named "GOL" (`GOL` = Game of Life). The canonical page is [**Conway's Game of Life**](https://rosettacode.org/wiki/Conway%27s_Game_of_Life). Note that Rosetta Code's canonical task on that page is narrower than Domus's program:

> Task: "show the action of the blinker (three adjoining cells in a row all alive), over three generations, in a 3 by 3 grid." Boundaries beyond the grid are dead (non-toroidal).

### API-verified survey findings

Queried via Rosetta Code's MediaWiki API (requires a browser `User-Agent`, otherwise HTTP 403):

- Section list endpoint: `https://rosettacode.org/w/api.php?action=parse&page=Conway%27s_Game_of_Life&prop=sections&format=json` → **176 sections**.
- Full page wikitext: `...&prop=wikitext&format=json` (~572 KB).

**Languages on `Conway's_Game_of_Life` relevant to our comparison:**

| Category | Languages (verified anchors) |
|---|---|
| Array / tacit languages | [APL](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#APL), [BQN](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#BQN), [J](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#J), [Uiua](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Uiua) |
| Stack / concatenative languages | [Forth](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Forth), [PostScript](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#PostScript), [RPL](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#RPL), [Quackery](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Quackery), [Retro](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Retro) |
| Golf-ish functional | [Wortel](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Wortel) (compiles to JavaScript; functional partial-application style, *not* pure postfix stack — 2 solutions, first is 443 chars on a fixed 5×5 blinker) |
| Esoteric languages | Befunge, Brainf\*\*\*, Intercal |
| Other non-mainstream | Ursala, Ol, Pointless, Furor, Cxc, zkl, Brat, Perl, Raku, etc. |

**Explicitly ABSENT** (verified against all 176 section names and full page wikitext):

- **GolfScript, CJam, 05AB1E, Jelly, Pyth, Vyxal, K, Burlesque, Stax, Factor, Joy, gs2, Brachylog, Sclipting, FALSE, Underload.**
- Also **no overflow subpages** for them: `list=allpages&apprefix=Conway's Game of Life` returns only the main page plus `/ALGOL 68`, `/C`, `/Java/Swing`, and `/Scala`.

### Why pure golf languages are missing: Rosetta Code category counts

Verified via `action=query&list=categorymembers` (task pages, capped at 500):

| Language | Rosetta Code task pages in category |
|---|---:|
| GolfScript | **0** (no `Category:GolfScript` at all) |
| 05AB1E / Jelly / Pyth / Brachylog / gs2 / Sclipting | **0** each |
| CJam | **2** (FizzBuzz, Hello World/Text) |
| Vyxal | **8** |
| Stax | **22** |
| Wortel | **43** |
| Burlesque | **70** |
| PostScript / Joy / Retro | **93 / 95 / 104** |
| K / BQN / APL | **200 / 310 / 337** |
| J / Forth / Factor / Quackery / Uiua | **500+** (API page limit) |

**Conclusion:** Rosetta Code has rich coverage of array languages (APL, J, BQN, Uiua) and classic stack languages (Forth, PostScript), but GolfScript and modern stack golf languages live on **Code Golf Stack Exchange** (and golfscript.com), not Rosetta Code.

### Esolangs wiki findings

- [`https://esolangs.org/wiki/Conway%27s_Game_of_Life`](https://esolangs.org/wiki/Conway%27s_Game_of_Life) is a **redirect** to [`Game of Life`](https://esolangs.org/wiki/Game_of_Life).
- That target article is **purely descriptive** (history, definitions, complexity theory, external links) — **it contains no code samples, no golf-language implementations, and no byte counts**.
- Esolangs `Category:Golfing languages` lists **143 languages**, with individual language specification pages (e.g. [GolfScript](https://esolangs.org/wiki/GolfScript), [CJam](https://esolangs.org/wiki/CJam), [Burlesque](https://esolangs.org/wiki/Burlesque), [FALSE](https://esolangs.org/wiki/FALSE), [Underload](https://esolangs.org/wiki/Underload)) — these are good for specs, not for GOL code corpora.

---

## 3. Deep comparison: GolfScript vs. Domus (closest match)

### 3.1 Primary sources and verification method

- Official site: [Home](http://www.golfscript.com/golfscript/), [Tutorial](http://www.golfscript.com/golfscript/tutorial.html), [Syntax](http://www.golfscript.com/golfscript/syntax.html), [Built-ins](http://www.golfscript.com/golfscript/builtin.html), [Examples](http://www.golfscript.com/golfscript/examples.html).
- Official interpreter source: [`darrenks/golfscript/golfscript.rb`](https://github.com/darrenks/golfscript/blob/main/golfscript.rb) ([raw](https://raw.githubusercontent.com/darrenks/golfscript/main/golfscript.rb)).
  - Header states: `# (c) Copyright 2008 Darren Smith. MIT License.` (**Darren Smith**, not "Darren Li").
  - Measured locally from the downloaded file (SHA-256 `84f932a624b19afe6ef2a3ebe09a9b832f765a87460a79cde22323615c468f38`, identical to upstream download): **19,231 bytes, 756 lines of Ruby**, stdlib-only.
  - By comparison, Domus's golfed interpreter `domus.py` is **4,480 bytes** of Python — about **4.3× smaller**.
- **Live execution verification:** Ruby 3.3 is installed in our environment. The 2008 `golfscript.rb` emits Ruby 1.8 strings like `Stack<<var`, which Ruby 3.x parses as heredocs and rejects (`SyntaxError`). We made a scratch copy in `/tmp` replacing only those generated-code string templates with `Stack.push(...)`, then ran GolfScript programs against Domus programs on the same test machine. All claims marked "verified live" below were confirmed that way.

### 3.2 Interpreter-level correspondence (verified in `golfscript.rb`)

Exact lexer patterns from source (outside table so Markdown pipes never split):

- GolfScript `golfscript.rb`: `IdentifierRx = /[a-zA-Z_][a-zA-Z0-9_]*/mn`, `NumRx = /-?[0-9]+/mn`, `CommentRx = /#[^\n\r]*/mn`, `TokenRx` alternates identifier / string / number / comment / `.` (pipe-separated regex alternatives).
- Domus `domus.py` (`R`): whitespace, `#` comment, `"..."`, `'` char literal, `:[a-z]+`, `[a-z]+`, `[A-Z]`, `\d+`, `_\d+`, two-char comparisons/shifts, fallback `\S`.

| Mechanism | GolfScript (`golfscript.rb`) | Domus (`domus.py`) |
|---|---|---|
| Lexer | Greedy regex (`TokenRx`) over identifier (`[a-zA-Z_]\w*`), string (`'...'` or `"..."`), signed number (`-` optional + digits), `#` comment, else any single char (`.`). Exact regex described below table. | Greedy regex `R` over whitespace, `#` comment, `"..."` string, `'x` char literal, `:name` (`:` + lowercase), variable (lowercase+), uppercase command (`A–Z`), number (`_` optional + digits), 2-char ops, else non-space char. Exact regex described below table. |
| Variables store | Flat global hash `$var_lookup` mapping names to Ruby instance variables `$_0`, `$_1`, ... via `eval` | List of scope dicts `D` (`D[0]` = global); `D` chain rebuilt per `callcl` |
| Assignment (`:x`) | Compiles to `[:assign, var(name)]`; executes `var_name = Stack.last` (**does not pop!**) | Pops stack (`v = p()`) and updates nearest scope containing `name`, else creates in innermost scope |
| Lookup of block variable | In `Gblock#go`: `when Gblock → "#{var_name}.go"` — auto-executes `Gblock` | In `ev`: `elif type(v) is C: callcl(F([v]+D[:i+1]))` — auto-executes with scope chain |
| `~` | `cc 1,'~','gpush ~a'` → `Gblock#~` calls `go`; `Gstring#~` compiles & runs string as code; `Garray#~` returns `@val` (unpack); `Numeric#~` is `~to_i` (bitwise NOT) | `~` checks `type(v) in (C, F)` → `evb(v)` (run block in current scope); else `u(~v)` (bitwise NOT) |
| `if` | Lazy ternary taking `cond {then} {else} if` (evaluates condition via `!`, pops cond result, executes only selected block `.go`). Order verified live (`1{10}{20}if` → `10`, `0{10}{20}if` → `20`). | `?` = `Q`: pops `e` (else), `t` (then), `c` (cond); runs chosen block via `ex`→`evb` in current scope or pushes plain value. |
| `while` | `cc 2,'while', "loop{a.go; !.go; break if gpop('while')!=0; b.go}"` — verified live that `{cond} {body} while` runs `cond` first | `W`: pops `b` then `a`, runs `evb(a)` (cond) then `evb(b)` (body) — verified live `{cond} {body} W` |
| `do` | `loop{a.go; !.go; break if ...}` (runs body first, post-test loop) | No `do` keyword (use `W` with counter setup) |
| Strings internally | `class Gstring < Garray`: subclasses `Garray` and stores byte codes (`a.unpack('C*')`, `pack('C*')` for output) with `ASCII-8BIT` encoding. Distinct type ID (`GStringId=2` vs `GArrayId=1`), coercible with arrays via `gscoerce`. | Latin-1 `str` with codes `0..255`, **not** a `list` (immutable). `B` converts between `str` and a list of byte ints. |
| Data types | Exactly 4 type IDs: `GIntId=0`, `GArrayId=1`, `GStringId=2`, `GBlockId=3`. **No dict/map type.** | Int, `str`, `list`, `dict` (`N` creates `{}`), `C` block (`C` subclasses `list` internally, dispatched by exact `type(...) is C`). |
| I/O | Reads **all of stdin up front** (`Stack << ... Gstring.new(STDIN.read)` or `LazyInput` if TTY); auto-prints whole stack at exit via `puts`; helpers `print`, `p`, `puts`, `n` (newline string). **No file I/O, no key read, no sleep, no clear-screen.** | Binary file/stdin/stdout `H`/`@` (`"-"` = stdin/stdout), `U` (print line), `V` (raw byte write), `K` (non-blocking key with arrow mapping & TTY cbreak auto-restore), `G` (ANSI clear screen), `Z` (sleep ms), `Q` (exit) |

### 3.3 Side-by-side translations (executed on both languages)

The GolfScript column was executed with `gs_modern.rb` (Ruby 3-compatible syntax-only copy of `golfscript.rb`); Domus column with `python3 domus.py -e`.

| Task | Domus | Verified Domus output | GolfScript | Verified GolfScript output |
|---|---|---|---|---|
| Named function | `{ 2 * } :dbl 5 dbl U` | `10` | `{2*}:dbl; 5 dbl p` | `10` |
| Map list | `[1 2 3]{2*}MU` | `[2, 4, 6]` | `[1 2 3]{2*}%` (implicit stack print or `` `p ``) | `[2 4 6]` |
| Ternary true | `1 10 20?U` | `10` | `1{10}{20}if` (`p` to print) | `10` |
| Ternary false | `0 10 20?U` | `20` | `0{10}{20}if` | `20` |
| While loop | `0:i {i 3<}{i U i):i} W` (note: Domus `W` runs cond then body; verified `0 1 2`) | `0\n1\n2` | `0:i{i 3<}{i`puts i):i}while` | `0\n1\n2` |
| Exec block now | `5 {2*} ~ U` | `10` | `5 {2*} ~` | `10` |
| Map range 0..n-1 | `5{2*}MU` | `[0, 2, 4, 6, 8]` | `5,{2*}%` | `[0 2 4 6 8]` |
| Fold sum | `0 [1 2 3]{+}TU` | `6` | `[1 2 3]{+}*` | `6` |
| Fold factorial 5 | `{:n n 1>{n n 1-fact*}{1}?}:fact 5 fact U` | `120` | `5,{1+}%{*}*` | `120` |
| Index string find | `"hello" "l" F U` | `2` | `"hello""l"?` | `2` |

*Note on GolfScript stack order (verified live):* `1{10}{20}if` yields `10` and `0{10}{20}if` yields `20`, confirming `cond {then} {else} if` order — the same order as Domus's `cond {then} {else} ?`. Similarly `0:i { i 3 < } { i p i):i } while` ran `cond` first and `body` second (printing `0 1 2`), matching Domus's `{cond} {body} W`. (Because GolfScript's `:` assignment does **not** pop, `0:i` stores `0` into `i` and also leaves `0` on the stack beneath it, so we use `;` after assignments when we want an exact stack depth.)

*Printing in GolfScript:* `` ` `` is `inspect` (converts value to GolfScript string literal text, e.g. `10` → `"10"`), and `p` is pre-defined in the GolfScript prelude as `{`puts}:p;` (inspect + `puts` + newline). That is why appending `` `puts `` (inspect then print raw string with newline) or `p` prints clean values. Domus's `U` simply prints with newline.

### 3.4 Seven key differences (and *why* Domus made them)

1. **Uppercase commands vs lowercase variables (`argsL` problem).**
   - GolfScript identifiers match `[a-zA-Z_][a-zA-Z0-9_]*` — case does not delimit identifiers. Verified live: `3:args 4:argsL argsL` returns `4`, because `argsL` is a single identifier in GolfScript.
   - Domus restricts variables to `[a-z]+` and commands to `A–Z`. Verified via Domus's `L('16*w argsL')` → tokens `[int(16), '*', 'w', 'args', 'L']`. This lets Domus write `argsL` or `16*w` or `showV` without spaces where GolfScript would need a space.

2. **`_5` instead of `-5` (fixing `5-3`).**
   - GolfScript's `NumRx = /-?[0-9]+/` matches `-` attached to digits. Verified live in GolfScript:
     - Program `5-3` leaves stack `[5, -3]` and prints `5-3` (two integers!).
     - Program `5 3-` prints `2` (subtraction).
   - Domus uses `\d+` for unsigned numbers and `_\d+` for negatives: `5-3` always lexes as `[5, '-', 3]` (subtraction). This eliminates a classic GolfScript lexical trap.

3. **Popping assignment + scope chains vs. non-popping global variables.**
   - GolfScript's `:x` leaves the value on the stack and variables are **all global** (`$_0`, `$_1` Ruby globals — zero local scopes, zero closures).
   - Domus's `:x` **pops** and searches an active scope chain `D` (`[global, outer_local, inner_local]`), giving functions real local variables that don't leak to callers (`LANGUAGE.md` and `tests` assert this). Domus also has the non-escaping local-block behavior and dynamic `~` behavior detailed in [`Paradigm.md`](Paradigm.md).

4. **Many punctuation glyphs mean different things.**
   Verified table (running snippets in both interpreters):

   | Glyph | Domus meaning | GolfScript meaning (verified live) | GolfScript example → output |
   |---|---|---|---|
   | `?` | Ternary | Power (`5 2?` → `25`), index on array (`arr idx ?`), find in block (`block ?`) | `5 2?` → `25` |
   | `.` | Index (`container key .`) | **Dup** (`Stack<<a;Stack<<a`) | `5 . +` → `10` |
   | `,` | Slice `start len ,` | Range `0..n-1` (`3,` → `[0 1 2]`), length on array/string (`"abc",` → `3`), filter on array+block | `3,` → `[0 1 2]` |
   | `=` | Equality | Equality on non-int (`a==b`) OR **array index** when 2nd arg is int (`[1 2 3] 1 =` → `2`, `"abc" 0 =` → `97` char code!) | `[1 2 3] 1 =` → `2`; `"abc" 0 =` → `97` |
   | `%` | Modulo | Modulo, map (`arr {body} %`), every-nth, clean split | `[1 2 3]{2*}%` → `[2 4 6]` |
   | `` ` `` | Break loop | Inspect / to-string (`ginspect`) — GolfScript's debug/inspect operator | — |
   | `$` | Over | Copy nth stack item or sort | — |
   | `@` | Write binary file / stdout | Rotate top 3 stack items | — |
   | `Q` / `V` | Exit process / raw byte write | Print quickref help / print version banner | — |
   | `T` / `M` / `W` / `N` / `U` / `H` / `K` / etc. | Domus uppercase builtins | Single uppercase letters in GolfScript are just **variables** (often unset = no-op!), since GolfScript builtins are lowercase words (`print`, `if`, `while`, `do`, `rand`, `abs`, `zip`, `base`, `and`, `or`, `xor`) or punctuation! | In GolfScript, `A` is a variable lookup, not append! |

   That last row is crucial: **GolfScript does not have an `A`–`Z` builtin table.** Its 26 uppercase letters are ordinary variable names (mostly unbound by default). Domus's decision to reserve *all* uppercase letters for commands is a structural departure from GolfScript and the main reason `domus.py`'s builtin table looks so different while sharing so many operators.

5. **Dictionaries and non-subclass byte strings.**
   - GolfScript has **no dict type** (`Gstring` *inherits* from `Garray`, so strings are specialized arrays of byte ints).
   - Domus adds real `dict` objects (`N` → `{}`, `P` put, `.` get with default `0` on missing keys — convenient for histograms/grids) and makes `str` a distinct non-list type with `B` converting string ↔ list of byte codes (`src/lz.dm` relies heavily on `B` for binary-exact byte arrays → Latin-1 output strings).

6. **Interactive terminal and file systems layer.**
   - GolfScript cannot do interactive input loops: stdin is read completely before the program runs (`STDIN.read`, or `LazyInput` reading up to newline only when TTY), it prints the stack when the program ends, and it has no file, sleep, clear-screen, or non-blocking keyboard builtins. Esolangs explicitly notes interactive input is impossible in standard GolfScript.
   - Domus's `K` (non-blocking key, maps arrow escape sequences `[A`/`[B`/`[C`/`[D` to `w`/`s`/`d`/`a`, cbreak mode automatically enabled and restored via `atexit`), `G` (clear), `Z` (sleep ms), `H`/`@` (binary file/stdin/stdout) are **new capabilities** that make interactive `life.dm` and `snake.dm` possible at all.
   - Domus also reassigns `V` (was GolfScript's version print) and `Q` (was GolfScript's quickref help) — showing Domus adapted GolfScript's minimal ASCII philosophy to an interactive interpreter.

7. **Error handling & syntax diagnostics (both minimal).**
   - GolfScript's parser warns on unmatched `{` / `}` via `pwarn` and continues.
   - Domus's parser `P` returns on `}` without tracking whether one was expected, so unmatched `}` silently truncates the program (verified `1U } 2U` prints `1` and exits 0 — listed as a still-open issue in [`ProjectStatus.md`](ProjectStatus.md)).

---

## 4. Second closest: CJam (operator-token influence)

Sources (all official CJam wiki on SourceForge, author aditsu — verified by downloading and reading the pages):
- [Home](https://sourceforge.net/p/cjam/wiki/Home/) · [Syntax](https://sourceforge.net/p/cjam/wiki/Syntax/) · [The stack](https://sourceforge.net/p/cjam/wiki/The%20stack/) · [Variables](https://sourceforge.net/p/cjam/wiki/Variables/) · [Operators](https://sourceforge.net/p/cjam/wiki/Operators/) · [Data types and literals](https://sourceforge.net/p/cjam/wiki/Data%20types%20and%20literals/) · [Differences from GolfScript](https://sourceforge.net/p/cjam/wiki/Differences%20from%20GolfScript/) · [Examples](https://sourceforge.net/p/cjam/wiki/Examples/)
- Supplemental: [Sp3000/CJam tutorial (`intro.rst`)](https://github.com/Sp3000/CJam/blob/master/docs/intro.rst) and [0.6.5 release notes](https://github.com/Sp3000/CJam/blob/master/docs/0.6.5.rst) (mirror repo by CJam user Sp3000).
- CJam's official interpreter is written in **Java** (`cjam-0.6.5.jar`). Its Java source is not hosted on a GitHub repo (distributed via SourceForge jars/wiki), and Java is not installed in this environment, so CJam claims below are verified against its official wiki pages and tutorial examples rather than live local runs.

### Verified facts from official CJam docs

- **Stack model:** "Every CJam program uses a stack that can contain any values. ... Variables are also pushed on the stack, and executed if they are blocks." (Official `The stack` page — **identical rule to Domus's block auto-execution**.)
- **Blocks & `~`:** `{ ... }` are first-class code objects. Tutorial `intro.rst` explicitly demonstrates:
  - `6 {7*} ~` → outputs `42` and explicitly notes: *"you may notice that `~` executes a block when used on blocks, but performs bitwise not when used on integers."* **Exact match to Domus's `~`.**
- **Assignment `:<var>`:** `intro.rst` and `Variables`:
  - "A variable is assigned to via `:<variable>`. For example, `{7*}:F 6 F` results in `{7*}42`" — and explains: *"When you assign something to a variable, it is not popped from the stack, so here the block gets outputted along with the 42."*
  - Only **26 variables, single uppercase `A`–`Z`, all global**, initialized at program start to values (`A=10, B=11, ..., L="", N=newline, P=π, S=" ", T=0, W=-1, X=1, Y=2, Z=3`).
- **Lexing and literals:**
  - Lowercase letters are operators (mostly 1 char, plus 2-char `e*` and `m*` families); uppercase letters are variables.
  - Adjacent letters and letters followed by digits **are not joined into identifiers** (explicit contrast with GolfScript).
  - Character literals: **`'a` — apostrophe plus one character with no closing quote** (`'!`, `'$`, `''` for apostrophe, no escape char in char literals). **Domus's `'x` / `'\n` syntax matches this style** (Domus extends with escape support `'\\n`, `'\\0`).
  - Strings use `"..."` only (backslash escapes `\"` and `\\` only). Integers are arbitrary precision (`long` + `BigInteger` in Java). **Negative literals use `-` (`-5`)** (no `_` negative prefix; `5 3-` or `5 m3`? Docs note `m` followed by numeric literal is an operator alias to avoid needing a space).
- **Control flow tokens (closest to Domus's glyph choices):**
  - **`?` is the ternary `if`** (renamed from GolfScript's `if` — official `Differences from GolfScript` page states: `The "if" operator is renamed to "?"`). Used in official wiki `Examples`: `{4=}{;}?` (cond `I=4` value, `{then}{else}` blocks, then `?` — i.e. `cond {then} {else} ?` order, same as Domus!).
  - **`w` is while loop:** release notes state: `Takes two blocks -- a condition followed by a loop body -- and performs a while loop. The condition is tested before each loop iteration` — i.e., `{cond}{body}w` (matches Domus's `{cond} {body} W` order, with lowercase `w` because CJam uses lowercase for builtins). Also `g` (do-while popping cond) and `h` (do-while keeping cond on stack).
  - `%` map, `*` fold/reduce, `/` each/split/divide, `f` for loop / map-with-extra-parameter.
- **Data model:**
  - Strings are **arrays of Java `char`**, with a distinct `Character` type — **not** `0..255` byte strings (`s`/`c`/`i` convert between int, char, string).
  - No dictionary/hash type listed among its five types (`Integer`, `Double`, `Character`, `Array`, `Block`).
- **Builtin count and notation:**
  - Single-char punctuation + lowercase letters, plus many 2-character `e*` (e.g. `e&` and, `e|` or, `e!` unique permutations, `e<` min) and `m*` (e.g. `mr` random, `mq` sqrt, `md` divmod, `mC` arccos) families — roughly **130+ operators** listed on its `Operators` wiki page. More 2-char operators than Domus's mostly single-character design.
- **I/O:**
  - Reads input on demand via `l` (read line), `r` (read token), `q` (read whole input) — an improvement over GolfScript's eager whole-stdin push for interactive batch input, though still line/token/all-at-once reading (no non-blocking single-key event loop).
  - Prints via `o` (raw print), `p` (inspect + newline), or auto-prints remaining stack at end. No file I/O, sleep, or clear-screen builtins listed.

**Synthesis — what CJam vs GolfScript explains in Domus:**
- From **GolfScript**: uppercase letters are *variables* in GolfScript, whereas Domus made uppercase letters *commands* — that comes from CJam's lowercase-letter-operators / uppercase-letter-variables philosophy, **inverted** by Domus so lowercase is variables and uppercase is commands.
- From **CJam**: `?` ternary, `w`/`W` while with `{cond}{body}`, `'c` char literals, `~` eval-or-NOT.
- **Deliberate Domus departure from both**: Domus rejects non-popping `:x` (it **pops**), rejects 26 global uppercase variables (it uses **multi-char lowercase variables + local frames**), rejects strings-as-char-arrays (it uses **Latin-1 byte strings + `B`**), and adds **dicts** and **terminal I/O**.

---

## 5. PostScript, Forth, and Forth-family languages

Non-golf stack languages matter here because Domus's own README names Forth and PostScript, and Rosetta Code has Game of Life programs in both.

### 5.1 PostScript — closest non-golf semantic relative

Sources: Rosetta Code [PostScript Game of Life](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#PostScript); Wikipedia [PostScript](https://en.wikipedia.org/wiki/PostScript); standard Adobe PostScript Language Reference (PLRM) semantics (note: adobe.com PDF was unreachable from our environment — PLRM-specific details below are standard reference facts corroborated by the RC program and Wikipedia, not direct PDF quotes).

**Real Rosetta Code entry** — 1,220 characters total (675 non-whitespace, 49 lines; computed in Python from API wikitext with `<syntaxhighlight>`/`<span>` tags removed and output block excluded):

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

*(Character counts from the subagent's cleaned extract: 1,220 chars including header lines, 675 non-whitespace. Code Golf SE [Q3434 answer a/9353](https://codegolf.stackexchange.com/a/9353) has a separate PostScript animated torus Game of Life entry at **515–529 bytes**, 20×20 grid reading initial pattern from file and waiting for Enter between frames.)*

**Why PostScript looks structurally like Domus's `life.dm`:**
- `/r1n { dup 0 lt { n add } if dup n ge { n sub } if } def` — stack-based torus wrap helper defined as `{ ... } def`, invoked by name (`r1n`) which **auto-executes** it. Same mechanism as Domus's `{ ... } :cnt`.
- `/y exch def /x exch def` — pops from stack into named locals ↔ Domus `:y :x`.
- Nested `0 1 n 1 sub { ... } for` summing 3×3 grid neighbors via `board x1 get y1 get add` then subtracting center (`board x get y get sub`) — nearly one-to-one with `src/life.dm`'s `cnt` (`g \ . c +` and `g k . -`).
- Condition logic `0 eq { 3 eq {1}{0} ifelse } { dup 2 eq exch 3 eq or {1}{0} ifelse } ifelse` ↔ Domus `c 3 = c 2 = g k . & |` (PostScript uses structured `if`/`ifelse`, Domus uses compact boolean algebra `=`/`&`/`|`).

**Key differences from Domus:**

| Feature | PostScript | Domus |
|---|---|---|
| `{ ... }` vs `[ ... ]` | `{ ... }` = executable procedure value (auto-runs when looked up by name); `[ ... ]` = **executable array** (executes enclosed code immediately and packs results into an array — like Domus's `M` in brackets!) | `{ ... }` = code block; `[ ... ]` = plain literal list of items on stack (does not execute enclosed code) |
| Variables | `/name` pushes literal name object; `/x val def` stores in current dict; `/x exch def` pops value | `:name` pops and stores into scope chain `D` |
| Ternary | `cond {then} {else} ifelse` (keyword operator after blocks) | `cond then else ?` (short glyph after values/blocks) |
| Loops | `init inc limit { body } for` (init/inc/limit consumed by `for`; loop value pushed each step), `forall` for arrays/strings, `repeat` for integer counts (`1000 { ... } repeat` ≈ Domus `1000 { ... } T`!) | `seq {body} T` where `seq` can directly be integer `n` or list/string |
| Numbers | Bounded machine ints/reals (`2147483647` = 32-bit limit in example) — no bignum | Arbitrary-precision Python ints |
| Strings | Mutable byte sequences `0..255` accessed with `get`/`put` — same byte range as Domus Latin-1 strings, but mutable in PostScript (Domus strings are immutable) | Immutable `str` `0..255`; lists/dicts mutable |
| Dictionaries | First-class (`<< >>`, `dict`, `put`, `get`, dictionary stack for dynamic scoping); missing key raises `undefined` | First-class (`N`, `P`, `.`); missing key returns `0` |
| Operator names / overload | Multi-letter words (`add`, `mul`, `div`, `exch`, `dup`, `pop`, `ifelse`), arithmetic-only `add`/`mul` | Single-char punctuation (`+ - * /`), overloaded across int/str/list |
| Lexing | Space-delimited names except delimiters `()[]{}<>/%`: `16{...}` needs no space, but `16*w` or `16 w mul` requires space before `w` (`16 w mul` or `16 w`... must write `16 w mul`, never `16*w`) | Self-delimiting single-char `A–Z` + punctuation; `16*w` works |

Side-by-side equivalents:
- Domus `{ 2 * } :dbl 5 dbl U` → PostScript `/dbl { 2 mul } def 5 dbl ==` (or `=`).
- Domus ternary `cond {then} {else} ?` → PostScript `cond {then} {else} ifelse`.

### 5.2 Forth — terminal cousins, distant syntax

Sources: [Rosetta Code Forth Life](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Forth) (1,923 chars / 81 lines, 1,283 non-whitespace; raw syntaxhighlight payload 1,818 chars), [Forth-2012 standard](https://forth-standard.org/standard/core), [`KEY`](https://forth-standard.org/standard/core/KEY) (Core, blocking), [`PAGE`](https://forth-standard.org/standard/facility/PAGE) and `KEY?` (optional Facility word set).

Core excerpt from Rosetta Code's Forth program:

```forth
 : rows    w * 2* ;
 create world size allot
 : foreachrow ( xt -- )
   size 0 do  I over execute  row +loop drop ;
 : show  ['] showrow foreachrow  cr ." Generation " gens @ . ;
 : life  begin gen 0 0 at-xy show key? until ;
```

Key contrasts:
- **`{` is not a block literal in standard Forth.** Functions are colon definitions (`: dbl 2 * ;`). Control structures (`if ... else ... then`, `do ... loop`, `begin ... until`) are compile-time words inside definitions. First-class code exists as execution tokens (`' xt` / `['] xt` / `execute` — see `foreachrow ( xt -- )` above), not `{ ... }` values.
- **Space-delimited words.** `16*w` is one undefined word; `:` must be followed by space in `: dbl`.
- **Strings are address-length pairs** (`s" ..."` returns `( -- c-addr u )` — two stack items, not a single value, per Forth-2012 standard).
- **Variables are memory cells** (`variable x`, `x @`, `x !`), not `:x` value bindings.
- **Terminal primitives match well:** Forth has `key?` (non-blocking key check, used in the RC program's `: life ... key? until`), `at-xy`, `page` (clear screen), `ms` (sleep) — clear analogues for Domus's `K` (`K` is non-blocking and returns `""` if no key pressed, mapping arrows to `wasd`), `G`, and `Z`.

Translations:
- Domus `{ 2 * } :dbl 5 dbl U` → Forth `: dbl 2 * ; 5 dbl .`
- Domus `cond then else ?` → Forth `cond IF then ELSE else THEN` (inside a definition).

### 5.3 RPL, Quackery, Retro, Factor, Joy (Rosetta Code & concatenative family)

- **RPL** ([Rosetta Code #RPL](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#RPL), 486 chars / 23 lines — shortest of the RC stack-language Life entries):
  - Uses `« ... »` for program objects (code values) and `{ ... }` for **lists** — **inverted braces** relative to Domus (`{...}` code, `[...]` list).
  - Example: `« ... → m n ... » 'NEXTGEN' STO` (program stored under name `'NEXTGEN'`, executed when variable name `NEXTGEN` is evaluated — close to Domus's named block auto-call!). Locals bound with `→ m n`. Control via structured `FOR ... NEXT`, `CASE ... THEN ... END`, plus postfix `IFT`/`IFTE` (closest to Domus `?`). Space-separated multi-letter commands (`DUP`, `STO`, `PUT`), bounded calculator numbers, uses matrix/list operators (`SUMLIST` = `∑LIST`, `RDM`, `AXL`).
  - Translation: Domus `{ 2 * } :dbl 5 dbl U` → RPL `« 2 * » 'dbl' STO 5 dbl` (display separately).
- **Quackery** ([Rosetta Code #Quackery](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Quackery), [Category:Quackery](https://rosettacode.org/wiki/Category:Quackery), [GitHub `GordonCharlton/Quackery`](https://github.com/GordonCharlton/Quackery)):
  - Concatenative language (~48–50 KB Python 3 compiler/environment). Data and code are both **nests** in `[ ... ]` ("Everything is code except when it is data"); nests execute only when explicitly run with `do`. Uses **bignums** (Python ints) like Domus.
  - Explicitly **has no variables** ("nameable ancillary stacks" fill that role), binds words via `[ ... ] is name` (no auto-call on lookup), space-delimited words. Rich combinators (`witheach` ≈ Domus `T` pushing items, `times` repeats count times, `iff`/`if` conditionals, `done` early exit ≈ Domus `` ` `` break).
  - RC Life program is 3,765 chars (136 lines) including turtle graphics and an embedded Python `time.sleep` snippet — far larger than Domus's 253 B text-grid Life.
- **Retro Forth** ([Rosetta Code #Retro](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Retro), 2,120 chars / 70 lines):
  - Forth dialect with **quotations** `[ ... ]` used as first-class code passed to combinators (`choose` ≈ `?` with quoted branches `[ #0 ] [ #1 ] choose`, `times`, `times<with-index>` ≈ `T`, `bi@`, `dip`, `if;`). Space-delimited, `#20` numeric sigils, typed prefixes (`n:`, `s:`, `v:`).
- **Factor** ([official quotations docs](https://docs.factorcode.org/content/article-quotations.html), [locals](https://docs.factorcode.org/content/article-locals.html), [strings](https://docs.factorcode.org/content/article-strings.html)):
  - No RC Life entry (verified). Exact **inverse** bracket convention: `[ ... ]` = quotation (code value), `{ ... }` = array literal (data). Quotations do **not** auto-run on variable lookup (run via combinators `call`, `if`, `each`, `map`). `::` / `[let` lexical locals support **full closures** (opposite of Domus's non-capturing blocks). Strings are mutable sequences of Unicode code points, not Latin-1 bytes. Full closures + large optimizing compiler vs Domus's 4.5 KB interpreter.
- **Joy** ([Wikipedia](https://en.wikipedia.org/wiki/Joy_(programming_language)), [Category:Joy](https://rosettacode.org/wiki/Category:Joy)):
  - No RC Life entry. Pure functional concatenative language (function composition rather than stack commands — though stack-based notation). `[ ... ]` serves for **both** lists and quoted programs (one bracket type for code and data, unlike Domus's `{...}` vs `[...]` split). No variables (`DEFINE name == ... .` binds definitions; combinators `i`, `if`, `map` execute quotations).
- **FALSE** ([Esolangs](https://esolangs.org/wiki/FALSE)) — *golf-adjacent minimalist ancestor*:
  - Wouter van Oortmerssen (1993); original compiler **1,024 bytes in 68000 assembly** ("goal of creating a powerful (and obfuscated) language with as small a compiler as possible").
  - Striking lexical similarities to Domus: single-character commands needing no spaces ("whitespace is ignored, but may be needed to separate consecutive integers"), `'c` character code literal, lowercase `a-z` variables with `:` store, `~` bitwise NOT, `?` conditional (`condition[true]?`), while loop `[condition][body]#`. Negative numbers use suffix `_` (`123_` — same underscore glyph as Domus's `_123`, but postfix!).
  - Key differences: lambdas use `[ ... ]` (not `{ ... }`, and executed explicitly with `!` or `?`/`#`, not auto-called by bare variable name — variables use `a:` to store and `a;` to fetch), only **26 scalar 32-bit integer variables** (no bignums, no lists, no dicts, no string values — `"..."` only writes to stdout directly, `{...}` is a comment!). Its compactness matches Domus's *spirit*, but its data model is tiny.
  - Translation: Domus `{2*} :dbl 5 dbl U` → FALSE `[2*]a: 5a;! .`
- **Underload** ([Esolangs](https://esolangs.org/wiki/Underload)) — *minimal-core contrast*:
  - Stack-based esolang (ais523, 2006) with only 8–9 single-char commands (`~ : ! * ( ) a ^ S`) where **every stack item is a string/program**. Code is executed via `^` (splice string into program), numbers are Church encodings (`:*` = 2), and it is Turing-complete even with just 2 commands (`:*()` variants documented on Esolangs).
  - Shares Domus's self-delimiting punctuation and minimal-core ethos, but lacks all data types and arithmetic builtins — purest possible extreme of minimalism, in contrast to Domus's small-but-general builtin set.

---

## 6. Modern and array golf languages — why they score lower

These languages beat or approach Domus on *standalone program byte counts* for specific numeric/matrix tasks, but diverge sharply on syntax model, scoping, tokenization, and interpreter philosophy.

### 6.1 Table of modern golf languages (summary with verified docs)

| Language | Execution model | Blocks / functions | Variables | Lexing & strings | Interpreter & builtins | Sources |
|---|---|---|---|---|---|---|
| **05AB1E** | Stack-based (`README`: "uses a stack memory model", implicit top-of-stack output) | No `{...}` block values; delimiter loops `F...}` / `ƒ...}` and vectorized map commands (`ε`, `€`, `δ`) | No `:name` named vars; uses registers/global array (`©` store, `®` load, `ˆ`/`¯` global array) | UTF-8 by default (optional `-c` custom "05AB1E encoding"); 1-char + Unicode/digraph commands; unterminated strings auto-completed; string compression | Elixir implementation, ~22 KB command reference (`docs/info.txt`), large task-specific catalog | [README](https://github.com/Adriandmen/05AB1E/blob/master/README.md), [`docs/info.txt`](https://github.com/Adriandmen/05AB1E/blob/master/docs/info.txt) |
| **Vyxal** | Stack-based | Lazy lambdas `λ ... ;` and map lambdas `ƛ ... ;` (v2) — functions, not Domus `{...}` blocks (`{...}` is loop structure) | Arrow-named variables (v2 `→x` / arrow store-load style — subagent noted v2 docs not re-fetched before wrap-up, treat exact arrow glyph details as approximate) | Custom Vyxal code page, Unicode glyphs, compressed strings, large builtin catalog | v2 Python / v3 Scala (`version-3` default branch); multi-MB repo | [GitHub `Vyxal/Vyxal`](https://github.com/Vyxal/Vyxal) |
| **Jelly** | Tacit **link/chain** composition, not a programmer-visible data stack | Links and quick modifiers (`€`, `Ð...`); no general inert `{...}` block literal | **No named user variables** | Custom Jelly SBCS code page (1 byte ↔ Unicode glyph), packed strings `“...”` | Python, ~1 MB+ repo, huge builtin glyph set | [`cairdcoinheringaahing/jellylanguage`](https://github.com/cairdcoinheringaahing/jellylanguage) |
| **Pyth** | Prefix, fixed-arity expression tree (Lisp-like), not concatenative | Prefix function forms (`L`/`M` lambdas), not stack blocks | Single-letter variables (`Q` implicit input) | Packed strings / dictionary compression; dense prefix ASCII | Python, ~1.6 MB repo | [`isaacg1/pyth`](https://github.com/isaacg1/pyth) |
| **K / ngn/k / q** | Array / tacit, expression evaluation (no scalar stack) | `{ ... }` **is** a function literal with implicit args `x`, `y`, `z` — superficially like Domus's braces, deeply different (immediately a function of up to 3 args, not an inert stack block) | `x:val` assignment (`:` glyph shared, semantics different) | Dense ASCII array glyphs | K interpreters can be compact in C (`ngn/k` lineage), but array semantics | [kdb+/q reference](https://code.kx.com/q/), [ngn/k](https://github.com/ngn/k) |
| **BQN** | Array / tacit | `{ ... }` is a BQN function body with implicit arg `𝕩` / `𝕨` and `←` local assignment — look-alike braces, array-function semantics | `←` binding, multi-char names | Unicode glyphs (`𝕩`, `∘`, `⊏`, `¯`), array rank machinery | Multiple large implementations (CBQN in C, self-hosted JS/BQN) | [BQN docs](https://mlochbaum.github.io/BQN/doc/), [GitHub](https://github.com/mlochbaum/BQN) |
| **Uiua** | Stack-based in machine model, **array-first and right-to-left** (verified from official tutorial markdown — see below), tacit modifiers | No `{...}` value blocks; `(...)` grouping and tacit modifiers (`⊸`, `⟜`, `⊙`, `≡` each, `⍥` repeat) | Bindings `Name ← ...` | Unicode glyphs, array notation `[...]` runs right-to-left | Rust, large runtime with GUI/audio/etc. | [uiua-lang/uiua](https://github.com/uiua-lang/uiua), [docs](https://uiua.org/) |

**Important correction we verified on Uiua's direction of execution:**
One subagent's draft claimed Uiua executes "left-to-right". We checked Uiua's official repo documentation (`site/text/other_tutorial/code_tactility.md` and `site/text/tutorial/Arrays.md` via GitHub API), which explicitly states:
- *"Uiua running code right-to-left..."*
- *"The code between the brackets runs from right to left as it normally would."*

So Uiua is **right-to-left** (like APL) on top of an array stack — **opposite** to Domus's left-to-right token stream. Its `{...}` is absent (Uiua uses `(...)`), and its Rosetta Code Life entry (`Life ← ↥⊙↧∩=3⊃⋅∘⊙∘2⊸˜-/+≡↻♭₂-1⇡3_3⊸¤`) is tacit array composition — very different in feel from Domus.

### 6.2 `ngn/k` note

Subagent B reported that querying `https://github.com/ngn/k` via the GitHub API at the time of research returned a tiny (~3 KB) repo whose default branch had a 27-byte `readme` (likely a redirect/moved repo during a branch/repo restructure — ngn/k historically lived at `ngn/k` or moved around). Rather than repeating unverified "40 KB C" claims, we flag K interpreter size as unverified from that fetch; what matters for Domus similarity is that K is array-based, not stack-concatenative.

---

## 7. Real Game of Life, Snake, and LZ77 programs — empirical comparison

### 7.1 Game of Life implementations across sources

Byte counts below are **author-claimed** from the cited sources (Code Golf SE headers or Rosetta Code character counts computed from wikitext). **Never compare byte counts without checking task specs and encodings.**

| Language | Size | Where / link | Task spec & encoding notes | Code excerpt |
|---|---:|---|---|---|
| **Stencil** | **6 bytes** (4 code + flags) | [CGSE a/149976](https://codegolf.stackexchange.com/a/149976) | Q3434 torus Life (`≥20×20`, animated, user input) — achieves 6B via **built-in Life/neighborhood primitives** (`3∊me` + `∊nlist` and Torus flags) | `3∊me` |
| **J** | **39 chars** | [CGSE a/12733](https://codegolf.stackexchange.com/a/12733) | Q3434 ("Shortest Game of Life"): **grid ≥20×20, torus wrap, user-input starting pattern, visible animation** — very close to Domus's Life spec (Domus adds seeded RNG and headless CLI) | `l=:[:+/(3 4=/[:+/(,/,"0/~i:1)\|.])*.1,:]` |
| **J** (2nd) | **45 chars** | [CGSE a/11936](https://codegolf.stackexchange.com/a/11936) | Same Q3434 torus animated spec (J tacit array code, *not* GolfScript — sometimes mistaken for stack code because of parentheses) | `(]+.&(3&=)+)+/((4&{.,(_4&{.))(>,{,~<i:1))&\|.` |
| **x86 asm (DOS)** | **32 bytes** | [CGSE a/204279](https://codegolf.stackexchange.com/a/204279) | Q3434 torus animated, direct VGA memory | raw machine code |
| **APL (GNU APL)** | 1-line function | [RC #APL](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#APL) | Takes square matrix, computes one generation (RC blinker wrapper calls it repeatedly). Rosetta task: 3×3 dead-border blinker | `Life←{↑↑1 ⍵∨.∧3 4=+/,¯1 0 1∘.⊖¯1 0 1∘.⌽⊂⍵}` |
| **APL (Dyalog Ext.)** | **26 B** / **34 B** (SBCS) | [a/216575](https://codegolf.stackexchange.com/a/216575), [a/215761](https://codegolf.stackexchange.com/a/215761) | Q216087 still-life test (26B) / Q145865 configurable B/S rule (34B). Infinite grid, batch classification, no animation or I/O loop; counts bytes in Dyalog's SBCS codepage | array stencil reductions |
| **PostScript** | **515–529 B** | [CGSE a/9353](https://codegolf.stackexchange.com/a/9353) | Q3434: **20×20 torus**, reads initial board from file argument, infinite loop, Enter between frames, renders via PostScript graphics (`rectfill`/`setgray`) | `/F{dup 0 lt{n add}if dup n ge{n sub}if}` etc. |
| **PostScript** | **1,220 chars** | [RC #PostScript](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#PostScript) | Random init, 200×200 torus (`r1n` wrap), graphics `fill`/`showpage`, 1000 frames | full listing in §5.1 above |
| **BQN** | ~9 lines | [RC #BQN](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#BQN) | Fixed 3×3 blinker for 3 generations, formats output with `<".#"` mapping (0→`.`, 1→`#` — same glyph convention as Domus!) | `Life←{ r←... s←∨´ ... }` (rank-shift array ops) |
| **Uiua** | 4 lines | [RC #Uiua](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Uiua) | Has **random initial grid and animation** (`⁅×0.6 ≡₀⋅⚂ ↯⟜⊚ 50` random init, `⍥(...)` repeat) — closest *spec* to Domus Life on Rosetta Code, though graphical/Unicode array output | `Life ← ↥⊙↧∩=3⊃⋅∘⊙∘2⊸˜-/+≡↻♭₂-1⇡3_3⊸¤` |
| **Wortel** | 443 chars (first) | [RC #Wortel](https://rosettacode.org/wiki/Conway%27s_Game_of_Life#Wortel) | Fixed **5×5** blinker (non-toroidal, padded via `@rep`), prefix-style `@let`/`@sum` blocks, heavy whitespace (205 of 443 chars are spaces), compiles to JS, no terminal I/O | `@let { life &m ~!* m &[a y] ... }` |
| **Jelly** | **38 B** (SBCS) | [CGSE a/162058](https://codegolf.stackexchange.com/a/162058) (Q162054) | Life transition link on 2D 0/1 matrix (batch, no animation, no keyboard); bytes counted in Jelly's custom 1-byte code page, not UTF-8 | `z0j@€0,0µ⁺ṡ3Z€ṡ€3S€€⁺Ḥ L€ḣ@"Ç+e€€7,9,6` |
| **Jelly** | **25 B** (SBCS) | [CGSE a/77959](https://codegolf.stackexchange.com/a/77959) (Q77745) | Input matrix ≤15×15 torus, count generations until **stability** (batch exit, not animated display) | `ṙ-r1¤SZµ⁺_\|=3` and `ÇÐĿ-LiṪÇ$$?` |
| **05AB1E** | **43 B** | [CGSE a/216161](https://codegolf.stackexchange.com/a/216161) (Q216087) | Classify "is it a still-life?" on infinite grid (batch). Author's own comment: *"matrix challenges aren't really 05AB1E's strong suit"* | `8Fø¾δ.ø}©4FÐ2Fø¾δ.ø}2F€ü3ø}OO·α567såD®Qˆ}¯Ù` |
| **Pyth** | **63 B** | [CGSE a/136028](https://codegolf.stackexchange.com/a/136028) | Searches for Life starting pattern maximizing newborns ("most newborn"), not a general animated Life simulator | `M}3-BGHeSm+F.n<VVM...` |
| **Charcoal** | **90 B** / **65 B** | [a/216100](https://codegolf.stackexchange.com/a/216100), [a/235897](https://codegolf.stackexchange.com/a/235897) | Still-life detector (90B) and 4-8-8 tiling Life (65B); ASCII-art/grid output | — |
| **brainfuck** | **715 bytes** | [CGSE a/233347](https://codegolf.stackexchange.com/a/233347) | Q3434 torus animated spec — classic comparison showing why tiny esolangs pay heavily in bytes | — |
| **GolfScript / CJam / Burlesque / Stax** | **None verified** | Searched Rosetta Code (main + subpages + category), Esolangs, and Code Golf SE search API | **We found no verifiable Game of Life submission with byte count in any of these four.** Official [GolfScript examples page](http://www.golfscript.com/golfscript/examples.html) has no Life, but lists **21-byte** Grid Computing, **29-byte** 1000 digits of π, and **77-byte** Sudoku solver | — |
| **Domus** | **253 bytes** (plain ASCII) | [`../life.dm`](../life.dm) / [`../src/life.dm`](../src/life.dm) | 20×16 torus, seeded RNG (`args[1]` or default `42` via Python `random`), `#` live / `.` dead, **both** interactive animation (`q` quits) **and** deterministic headless CLI (`life.dm N SEED`) | `{n{:k k w%k w/cnt g k.-:c c3=c2=g k.&\|}M}:step` (Domus, 1 line) |

### 7.2 Code-shape comparison on the same Life step

Domus's neighbor + B3/S23 step from [`src/life.dm`](../src/life.dm):

```text
{n{:k k w%k w/cnt g k.-:c c3=c2=g k.&|}M}:step
```

And PostScript's `/neighbors` + cell rule from Rosetta Code (literate spacing):

```postscript
/neighbors { /y exch def /x exch def 0
  y 1 sub 1 y 1 add { r1n /y1 exch def
  x 1 sub 1 x 1 add { r1n /x1 exch def
      board x1 get y1 get add
  } for } for
  board x get y get sub
} def
... board x get y get 0 eq { 3 eq {1}{0} ifelse } { dup 2 eq exch 3 eq or {1}{0} ifelse } ifelse
```

Why **PostScript's code shape is closest among the languages that actually have Life listings**:
- Both decompose into small named procedure/block helpers stored by name (`{...} def` vs `} :cnt`).
- Both use explicit loops over a flat or 2D index space on a data stack, popping indices into locals (`/x exch def` vs `:x`).
- Both compute neighbor sums by explicit indexing and addition (`board ... get ... get add` vs `g \ . c +`) rather than array-language stencil convolution primitives (`APL` `∘.⊖`, `J` `|.` rotations, `Jelly` `ṡ3`).
- PostScript's version is ~1,220 chars unminified because its operator names are multi-letter words (`exch`, `add`, `sub`, `ifelse`, `mul`) and it draws vector rectangles; Domus packs the same style into 253 bytes using 1-char symbols, implicit builtin overloading, ANSI text output, and compact boolean `&`/`|` instead of nested `ifelse`.

By contrast, array/tacit entries (APL 1-liner, J 39 chars, Jelly 25/38 B) get their extreme brevity from **matrix shift/rotate/zip built-ins** and custom single-byte code pages — a fundamentally different mechanism from Domus's scalar stack + loops, and one that cannot write interactive WASD+arrow Snake or binary LZ77 just by shuffling matrices.

### 7.3 Quantitative code-text characteristics

From Subagent D's character-level metrics on Domus's shipped `.dm` files vs. comparable Life snippets (note: metrics describe *text texture*, not algorithmic quality):

- **Domus `life.dm` / `snake.dm` / `lz.dm`:** ~40–47% punctuation/operator characters, **~79–89% single-character tokens**, and very low whitespace density (`life.dm` has **19 spaces in 253 bytes = 7.5%**). Whole program is 1 line.
- **Rosetta Code Wortel Life:** 443 characters with **205 whitespace characters (~46%)**.
- **Rosetta Code Forth/PostScript:** hundreds of spaces/newlines and multi-letter words (`exch`, `ifelse`, `repeat`, `forall`).
- **Jelly / 05AB1E:** ~0–1 spaces — equally dense, but using a **non-ASCII code page** and packed/compressed literals.

So Domus quantitatively sits **inside the golf-language density regime**, while remaining plain ASCII source with no compression or custom code page.

### 7.4 Snake and LZ77 comparisons

**Snake** (Domus [`snake.dm`](../snake.dm) = **441 bytes**):
- Specs Domus implements and tests: 24×16 board, walls kill, self-collision kills, food `*` grows snake & adds 1 score, food never spawns on body, opposite-direction reversals ignored, **WASD and arrow keys** interactive, `q` quit, 120 ms frame, `GAME OVER`, **and deterministic headless mode** (`snake.dm MOVES SEED` printing `score=... alive=...` and 24×16 grid). Verified by 2,990 differential cases and a real PTY test.
- What we found on Code Golf SE and elsewhere:
  - **APL (dzaima/APL) — 233 bytes** ([a/216105](https://codegolf.stackexchange.com/a/216105), Q7241 "Recreate the classic snake Game"): smallest golf-language Snake found, but relies on the external **Processing GUI library** (`P5.draw`, `P5.kp`) for drawing and key events, uses WASD only (no arrow keys, no seeded RNG, no headless text output, no `q` quit terminal mode).
  - **JavaScript — 512 bytes** ([a/4518](https://codegolf.stackexchange.com/a/4518), Q4480 "Recreate a 'Snake' game in a console/terminal"): uses HTML DOM `<pre>`/`innerHTML` rendering and `setTimeout`, browser `onkeydown` — again depends on a browser runtime, no deterministic headless mode.
  - Other Q4480/Q7241 entries: 8086 asm 390 B (`/a/4548`), Bash 507/578 chars, Python 2 816 B, Ruby 316 B, Java 2,239 B. **No pure code-golf language (GolfScript, CJam, Jelly, 05AB1E) had a full comparable Snake submission** in the challenges we found.

**LZ77** (Domus [`lz.dm`](../lz.dm) = **335 bytes**):
- Compressor **and** decompressor in one file, lossless across all 256 byte values, ~4050-byte look-back window, match lengths 4–19, byte-aligned tokens with NUL escaping. Verified by 65 round-trip tests (files + pipes).
- **Code Golf SE search for `LZ77` / `LZ77 compression` returned 0 challenge questions; Esolangs search for `LZ77` returned 0 hits.** There is essentially no golf-language community benchmark for two-way binary LZ77 to compare against.

**Takeaway on program sizes:** Raw byte tables make it look like Domus's 253-byte Life is larger than Jelly's 25-byte or J's 39-char entries. Once you account for (a) torus + seeded RNG + interactive animation + headless CLI all in one file, (b) plain ASCII with zero code-page or packed-string tricks, (c) no built-in Life/matrix-convolution or GUI libraries, and (d) a **4,480-byte interpreter** also included in the budget, Domus's combination is in a different — and unusually demanding — class.

---

## 8. Calibrated similarity ranking (10-axis rubric)

The subagents each scored their assigned group independently on the rubric below. Raw scores from separate subagents had **group bias** (each group's winner got inflated numbers relative to other groups, e.g. one group gave GolfScript 46/50 on axes where GolfScript's actual data model lacks dicts and I/O is minimal). To produce one consistent table, we **re-scored every language against the exact same 10 anchors** based on verified primary facts and our live checks.

### Rubric (score 0–5 per axis; higher = **more similar to Domus**, NOT "better language")

| # | Axis | What a 5 means |
|---:|---|---|
| 1 | **Computational model** | Left-to-right concatenative stack machine, no precedence, single scalar data stack |
| 2 | **Blocks as first-class code** | `{...}` literal pushes inert code value distinct from `[...]` list/array |
| 3 | **Variables & scoping** | `:x` assignment syntax, named multi-char variables, block auto-call on lookup, lexical locals + `~` current-scope execution |
| 4 | **Tokenization / lexing** | Self-delimiting single-char commands + multi-char variables, minimal spaces, `_` or clean negative literals, `#` comments, plain ASCII |
| 5 | **Control flow & HOFs** | `cond then else ?` ternary, `{cond}{body}` while, item-pushing for loop, map returning list, loop break |
| 6 | **Data model** | Bignum ints, **both** mutable lists and mutable dicts built-in, strings distinct type from lists |
| 7 | **String / byte model** | Byte strings of `0..255` (Latin-1/binary-exact), distinct from lists, ord/chr & byte conversion |
| 8 | **Operator notation** | Dense single-char punctuation/letter operators overloaded by type (like `~`, `*`, `/`), few 2-char families, no built-in task magic |
| 9 | **I/O & interactive terminal** | Built-in binary file/stdin/stdout, non-blocking key read, clear screen, sleep — enough to write interactive terminal games without external libraries |
| 10 | **Golf philosophy & interpreter minimalism** | Very small interpreter in a high-level language, small general-purpose core, no heavy reliance on string compression or custom byte codepages |

### Scores (calibrated)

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
| 9 | **K (ngn/k)** | 2 | 2 | 1 | 1 | 2 | 3 | 2 | 3 | 1 | 3 | **20** |
| 11 | **Vyxal** | 5 | 2 | 2 | 1 | 2 | 2 | 2 | 1 | 1 | 1 | **19** |
| 11 | **Wortel** | 2 | 3 | 2 | 2 | 3 | 3 | 1 | 2 | 0 | 1 | **19** |
| 13 | **Uiua** *(corrected for right-to-left)* | 2 | 1 | 1 | 1 | 3 | 3 | 2 | 2 | 2 | 1 | **18** |
| 14 | **Pyth** | 1 | 2 | 1 | 1 | 2 | 3 | 1 | 1 | 1 | 1 | **14** |
| 15 | **Jelly** | 2 | 1 | 0 | 1 | 2 | 3 | 1 | 1 | 1 | 1 | **13** |

*(Reference scores also considered: Quackery ~20, Retro Forth ~19, BQN ~14, APL/J ~15–16, Stax ~20, gs2 ~19, Nibbles ~12 — all clearly below GolfScript/CJam.)*

### Key calibration notes (why scores differ from raw subagent drafts)

- **GolfScript = 39, not 46 or 42:**
  - Model 5, Blocks 5 (`{...}` code vs `[...]` arrays).
  - Variables/scoping **4** (identical `:x` glyph and block-auto-call on lookup, but assignment doesn't pop, variables are global with zero local frames/closures).
  - Lexing **4** (spaceless punctuation + greedy multi-char identifiers, but letters of *any* case merge (`argsL` is one name), negatives use `-` which collides in `5-3`, and uppercase letters are variables rather than commands). We dropped it from 5 to 4 because of these real tokenization differences verified by live runs.
  - Control **4** (`if` lazy ternary and `while` `{cond}{body}` have exact Domus order — verified live — and `%` maps, `/` iterates, `*` folds, but operator names differ (`if` not `?`, `while` not `W`, no built-in `T` over ints or backtick break, `` ` `` is inspect)).
  - Data **3** (bignum, arrays, strings, blocks — **no dicts**, mutable reference vs copy semantics differ).
  - Strings **4** (internally byte arrays `0..255` via `unpack('C*')` with `ASCII-8BIT`, close to Domus Latin-1, but strings subclass `Garray` rather than being a non-list type).
  - Operators **5**, I/O **1** (stdin pushed up front, auto-print stack at exit, no files/keys/sleep), Minimalism **4** (19 KB single Ruby file, ~45–50 named primitives, no Life/compression builtins — good, but Domus's is 4.48 KB).
- **CJam = 34:** `?` ternary, `w` while, `'c` literals, `{}` blocks, `~` overloading and lookup auto-call are strong matches; held back by 26 global uppercase pre-initialized variables (`A=10`), non-popping `:A`, `char`-array strings, no dicts, and ~130+ operators including `e*`/`m*` families and Java runtime.
- **Uiua = 18 (corrected from 24):** after verifying from official docs that Uiua executes **right-to-left** (not left-to-right), its model score drops from 4 to 2, and its stack is array-rank tacit with Unicode modifiers and `(...)` rather than `{...}` blocks.
- **PostScript = 31:** leads on strings (5: `0..255` byte strings) and strong procedure semantics, loses heavily on space-delimited multi-letter operators (2 on lexing, 2 on operator notation) and bounded ints/no keyboard loop.
- **FALSE = 30:** ranks high for minimalism and single-char lexing spirit (plus `'c` and `?`), penalized hard on data model (1) because it has no lists, dicts, bignums, or string values.
- **Burlesque = 25:** stack-based with `{...}` blocks, but `{...}` is a data list *and* code container (no separate list literal), arithmetic uses `?+`/`.+` prefixes, `ie` expects `{then}{else}cond` order, `w!` while takes `{body}{pred}` (body first), globals via `%a=5` in one Map, ~123 builtins in ~176 KB Haskell.

---

## 9. Final synthesis: Domus's family tree

Putting all sources together, Domus is best understood as:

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

The single most accurate one-sentence description from our comparison is:

> **Domus is GolfScript's compact concatenative core, cross-bred with CJam's ternary/character token choices and PostScript's byte strings and procedure style, extended with local scopes, dictionaries, and an interactive terminal layer — and golfed down into 4.5 KB of Python so that full interactive games and binary compression fit into 253, 441, and 335 bytes.**
