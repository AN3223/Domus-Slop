# Syntax and Expressivity in Domus

> **Scope:** Analysis of how Domus's syntactic choices relate to its expressive power, compactness, and cognitive cost. Examples and outputs verified against `domus.py` and `domus_reference.py` at git commit `8f26ff4`.
> **Companion references:** Functional capabilities and exact scoping rules in [`Paradigm.md`](Paradigm.md); peer language comparison in [`PeerLanguages.md`](PeerLanguages.md); specification in [`../LANGUAGE.md`](../LANGUAGE.md).

Domus code examples below are runnable via `python3 domus.py -e '<code>'` (and identical on `domus_reference.py`); `# ->` comments show verified outputs. Passages about design trade-offs and research directions are interpretive analysis rather than empirical claims about language performance.

---

## 1. Core thesis: syntax is a compression scheme for computation

Most languages design syntax so that **structure is explicit to the reader**: function call parens, commas between arguments, keywords like `if`, `while`, `return`, and `def`, delimiters marking statement boundaries, and operator precedence tables.

Domus starts from a different question:

> How much computational information can be **omitted from the text** without making the program ambiguous to the interpreter?

Consider a minimal arithmetic program:

```text
6 7*U
# -> 42
```

Compared with Python's `print(6 * 7)`, the following information is still present in the computation, but no longer written down character-by-character in the source:

| Information encoded in typical languages | How Domus encodes it |
|---|---|
| Calling a function (`f(...)`) | Implicit: a token executes when encountered. |
| Argument count (`add(a, b)` = 2) | Part of the operator's definition (`ar(f)` pops two values, unary `un(f)` pops one). |
| Argument order (`a` then `b`) | Fixed convention: `a` is deeper on the stack, `b` is on top. |
| Evaluation order | Left-to-right token order, one global stack. |
| Expression boundaries (parentheses) | Stack effects: every operator consumes and pushes known stack positions. |
| Return statement (`return x`) | Leaving `x` on the stack. |
| Operator precedence (`a+b*c`) | Unnecessary — evaluation is strictly sequential (`*` is executed before `+` only if it comes earlier in text). |
| Binding names to temporary expressions | Stack values travel directly to the next consumer. |

**Key lesson:** The deepest syntactic compression comes from **eliminating redundant structural information**, not from abbreviating keywords. Renaming `print` to `U` saves 4 characters; eliminating call parentheses, commas, and precedence rules shrinks *every* expression in the language.

This aligns Domus with **concatenative** languages (Forth, PostScript, Joy, GolfScript): in concatenative languages, the basic operation of combining two programs is `composition` — running one after another with the stack carrying the data between them.

---

## 2. One block construct replaces multiple grammatical categories

Domus has very few syntactic forms:

| Surface form | What it produces |
|---|---|
| `123` | Integer literal |
| `"abc"` / `'x` | String literal (multi-char or 1-char) |
| `[ ... ]` | List construction (collects stack items since `[` into a Python list) |
| `{ ... }` | Code block (`C`) — pushed as a value without executing |
| `:name` / `name` | Variable assignment / variable lookup |
| `[A-Z]` and punctuation | Built-in commands, each self-delimiting |

Contrast the syntactic overhead of mainstream languages, which introduce distinct grammar rules for:

- function declarations (`def f(x): ...`),
- conditional statements (`if c: ... else: ...`),
- loop statements (`for i in xs: ...`, `while c: ...`),
- anonymous functions (`lambda x: ...`),
- list comprehensions (`[e for x in xs if p]`).

In Domus, all of those are **combinations of the same three pieces**: a block value `{ ... }`, a control operator (`?`, `W`, `T`, `M`, `~`), and the stack. There are no keyword tokens (`if`, `for`, `while`, `def`) in the language at all.

**Lesson — combinatorial expressivity vs. additive expressivity:**
- **Additive expressivity:** adding a feature to the language adds a new grammatical construct (`for` loop, `if` statement, etc.) — more parser rules, more reserved keywords, more special cases.
- **Combinatorial expressivity:** the same small set of constructs interacts to express many control and data patterns. `{ ... }` works as a function body, an `if` branch, a `while` condition, a `while` body, a `for` body, or a map body without changing its syntax.

Domus is small *syntactically* because its grammar doesn't know what a loop, function, or conditional is. Those concepts live in the semantics of a handful of built-in operators operating on `{ ... }` values.

---

## 3. The `?` operator: unifying values and computations

`?` is a striking illustration of how semantic choices affect expressivity. Its implementation (`Q` in `domus.py`) is:

```python
e=p(); t=p(); c=p(); ex(t if c else e)
```

where `ex(v)` does:

```python
def ex(v): u(v) if type(v) not in (C, F) else evb(v)
```

So `?` inspects whether the selected operand is a **block**:
- If it is a block, it is **executed** in the current scope.
- If it is an ordinary value, it is **pushed onto the stack**.

This one three-token construct (`cond then else ?`) supports four common programming patterns without separate syntax:

| Pattern | Domus expression | Equivalent Python |
|---|---|---|
| Value selection | `cond 10 20 ?` | `10 if cond else 20` |
| Statement branching | `cond { act1 } { act2 } ?` | `if cond: act1() else: act2()` |
| Mixed value + computation | `cond { expensive } 42 ?` | `expensive() if cond else 42` |
| Optional execution | `cond { act } {} ?` | `if cond: act()` |

Plain values are also tested directly:

```text
0 { 7 } 42 ? U
# -> 42
```

```text
1 { 7 } 42 ? U
# -> 7
```

### A real size reduction that came from noticing this

When `src/life.dm` was first written, its random seed line read:

```text
args L { args 1 . I } { 42 } ? X
```

The author treated `?` like a statement-level `if`, wrapping the `42` default seed in a `{ ... }` block just in case a value needed to be a block. Once it was clear that `?` **pushes plain values directly**, `{ 42 }` was redundant: `42` can be passed bare.

Changing `{ 42 }` to `42` in `src/life.dm` (applied in commit `8f26ff4`) reduced the minified `life.dm` from **255 to 253 bytes** — and the `src/life.dm` → `life.dm` exact reproduction check in `tests/test_minify.py` verifies it. (Notice that `src/snake.dm` had *already* used the shorter form `args L { args 1 . I } 42 ? X` — an example of two similar files diverging because of implicit assumptions about syntax.)

**Lesson:** When values and deferred computations occupy the same syntactic slots, **entire categories of special-case syntax disappear** — and programs written with simpler assumptions become both shorter and easier to optimize.

---

## 4. The stack as an implicit communication channel

In functional pipeline style, the stack is a shared unnamed parameter space between adjacent operations.

Consider mapping doubling over `0..4` and summing the result:

```text
5{2*}MU
# -> [0, 2, 4, 6, 8]
```

```text
5 { 2 * } M Y U
# -> 20
```

Compare with Python:

```python
print(sum(i * 2 for i in range(5)))
```

In Domus's version there is:
- no loop variable declaration (`for i in ...`),
- no mention of the loop variable `i` (the item pushed onto the stack by `M` is consumed implicitly by `*`),
- no `lambda`, `range`, or `print(...)` wrapper parentheses.

Similarly, inside `src/snake.dm`, `t` advances the snake without taking parameters in parentheses — it reads global state (`w`, `n`, `q`, `f`, `s`, `d`, `lv`, `m`) and stack/scope values directly.

### Why the language mixes stack and named variables

Look at Domus's three actual programs in `src/`:

- **Short-lived dataflow lives on the stack.** Arithmetic chains like `y i 1 - + h + h %` or `c 3 = c 2 = g k . & |` leave intermediate values on the stack.
- **Long-lived state lives in named variables.** Board width `w`, height `h`, grid `g`, snake body `q`, food `f`, score `s`, direction `d`, and loop cursors (`i`, `j`, `k`) are stored with `:name`.

This hybrid is itself an expressivity lesson:

> Variables are partly an artifact of a language's communication model, not a requirement of computation. When a value flows straight from one operation to the next, giving it a name adds text without adding computation. Conversely, when state must survive many steps, persist across helper calls, or be referenced in non-linear ways, explicit names keep programs comprehensible.

Domus's real programs sit at a pragmatic equilibrium — pure stack golf (`\`, `$`, `:`, `;` juggling) for short expressions, named variables for state machines and grids.

---

## 5. Syntax scales with algorithm structure, not grammar overhead

Examine the core computational logic of the three programs:

**Game of Life B3/S23 rule** (`src/life.dm`) — for neighbor count `c` and current cell `g k .`:

```text
c 3 = c 2 = g k . & |
```

Tested across all four truth combinations:

- `c=3` (`alive` 0 or 1): birth or survival → `1`
- `c=2, alive=1`: survival → `1`
- `c=2, alive=0`: stays dead → `0`
- otherwise → `0`

Verified example run:

```text
3 :c 1 :alive c 3 = c 2 = alive & | U
# -> 1
```

Compare with Python:

```python
(c == 3) or ((c == 2) and grid[k])
```

The logical structure (`==`, `and`, `or`) is nearly isomorphic to the Domus token sequence; precedence and parentheses are removed because postfix evaluation replaces them with stack order.

**Snake collision logic** (`src/snake.dm`):

```text
np n / ! np w % hd w % - :u u u * 2 < & q np F ) ! &
```

Broken down into its four clauses (documented in `src/snake.dm`):
1. `np n / !` — `np // n == 0` (true iff `0 <= np < n`, bounds check).
2. `np w % hd w % - :u` — horizontal offset `u = (np % w) - (hd % w)` stored in local `u`.
3. `u u * 2 <` — `u*u < 2`, rejecting horizontal wrap-around (`|u| >= 2` across row boundaries).
4. `q np F ) !` — `1` iff `np` not found in snake body list `q` (`F` returns `-1` → `)` gives `0` → `!` gives `1`).

Each clause pushes `1` or `0` and `&` combines them with bitwise AND. No `if`, `and`, comparison nesting, or parentheses are needed.

**LZ77 token packing** (`src/lz.dm`):

```text
i q - 16 * l 4 - + 256 + :c
```

A two-operand position difference, scaling by 16, adding length offset and a constant flag offset — written as pure stack arithmetic.

The same grammar supports cellular automata, real-time games, and binary compression without **a single new syntactic production**.

---

## 6. Tokenization as syntax: encoding grammar in the character alphabet

A subtle but powerful part of Domus's expressivity lies in its **lexer regex**, not its parser:

```
:[a-z]+  |  [a-z]+  |  [A-Z]  |  \d+  |  _\d+  |  "..."  |  'x  |  <=|>=|!=|==|<<|>>  |  \S
```

Domus assigns different **roles** to disjoint slices of the ASCII character set:

| Character class | Syntactic role | Self-delimiting? |
|---|---|---|
| `A–Z` | Single-character commands | Yes — one character per command |
| Punctuation (`\S` fallback + 2-char operators) | Operators, delimiters, stack ops | Yes (except `<=`, `>=`, `!=`, `==`, `<<`, `>>`) |
| `[a-z]+` (lowercase) | Variable names (multi-character greedy) | Only ends at non-lowercase or `:name` boundary |
| `\d+` and `_\d+` | Non-negative and negative integer literals | Ends at first non-digit (`_` is excluded from `\d`) |

### Consequence 1: operators never need surrounding spaces

Because `16*w` can never be a single identifier, it unambiguously lexes as three tokens:

- `16` (integer), `*` (command), `w` (variable).

In Forth or PostScript, `16*w` is **one word token** and fails (`16` then `*` then `w` would require spaces). In GolfScript, letters of *both* cases merge into identifiers (`/[a-zA-Z_][a-zA-Z0-9_]*/`), so `16*w` also merges letters into one identifier `w`-style word. Domus's uppercase/lowercase split eliminates the need for spaces in `16*w` and `w h*` (the `*` separates `w` and `h`).

### Consequence 2: `argsL` splits into `args` + `L`, and `20:w16:h` works

Domus's builtins are uppercase, variables lowercase, so commands can butt directly against variable names without spaces:

```text
20:w16:h w h*:n n U
# -> 320
```

```text
20:w 16:h w h*:n
```

In `argsL`, `args` is `[a-z]+` and stops before `L`, which matches `[A-Z]` as the length builtin. This is why `argsL`, `showV`, `cnt U`, and `step :g` need so few spaces in `life.dm` (the whole 253-byte `life.dm` is a single line with only 19 spaces — verified with `wc -c life.dm` = 253 and `grep -o ' ' life.dm | wc -l` = 19).

### Consequence 3: `_5` avoids the `5-3` ambiguity

Why not use `-5` for negative numbers, as Python and GolfScript do?

In GolfScript, numbers match `/-?[0-9]+/` before operators — so `5-3` lexes as `5` and `-3` (two numbers, no subtraction!). GolfScript forces writers to write `5 3-` or `5 - 3`.

In Domus, numbers are `\d+` (unsigned digits only) and negative literals are `_\d+`:

- `5-3` lexes as `5`, `-`, `3` → subtraction (`5 3-` works identically).
- `_5` lexes as one integer `-5`.

For example, in `src/snake.dm`, `nd` evaluates to `-1` without `-1` appearing in the source text:

```text
"" :m "dsaw" m F m L ! - U
# -> -1
```

(`"" :m` sets an empty move string; `"dsaw" m F` returns `0` because the empty string matches at index `0`; `m L !` computes `not len(m)` = `1`; `0 - 1` = `-1`.) Writing `-1` literally in source would instead lex `-` (subtraction) followed by `1` — two tokens that underflow the stack when no operands are present.

**Information-design lesson:** *Choose token alphabets around the adjacency patterns of the tokens they contain.* Separating high-frequency commands (`A–Z`, punctuation) from variable names (`[a-z]`) and numbers (`\d+`) turns large portions of the whitespace budget into optional formatting rather than mandatory delimiters.

### Caveat: `:name` vs `: name` (space after colon matters!)

In Domus's regex, `:[a-z]+` comes *before* `[a-z]+`, while bare `:` falls through to `\S`:
- `:w` is one token (`assign 'w'`, pops stack).
- `: w` is **two** tokens: `:` (`dup`, duplicates top of stack!) followed by `w` (loads variable `w`).

`src/snake.dm` exploits this compactly: `b p : w / +` uses `: w` (colon + space + `w`) as **dup `p`, load `w`** (computing `p + p // w`). Note that `:` in stack snippets and comments must therefore be written with a space before any variable name unless assignment is intended.

---

## 7. Semantic overloading: expressive density vs. conceptual coherence

Domus uses a small set of single-character operators across multiple data types. This multiplies the number of behaviors expressible per character:

| Operator | Integers | Strings | Lists | Blocks |
|---|---|---|---|---|
| `+` | Add | Concatenate | Concatenate (new list) | Falls back to Python list `+` (loses `C` tag — gotcha) |
| `*` | Multiply | Repeat (`s n *`) | Repeat (`l n *`) | Not meaningful |
| `*` (reversed `b`) | — | Join list (`list str *` → `sep.join(list)`) | — | — |
| `/` | Floor division | Split (`s sep /` → `s.split(sep)`) | — | — |
| `~` | Bitwise NOT | — | — | Execute in current scope |
| `.` | — | Index char (`"abc" 0 .` → `"a"`) | Index | Dict lookup (missing → `0`) |
| `,` | — | Slice | Slice | — |

Look at `src/life.dm`'s `show` function:

```text
h { :r w { :q g r w * q + . 35 46 ? } M B } M "\n" * }
```

Four overloaded symbols do heavy lifting:
- `.` indexes the flat grid `g`;
- `?` picks character codes `35` (`#`) or `46` (`.`);
- `B` converts a list of byte codes into a string;
- `"` `\n` `" *` — a list `*`-multiplied by a separator string means `"\n".join(list)` in Domus!

**Lesson — semantic density pays off when meanings are conceptually related.**
- `*` meaning multiply on numbers, repeat on sequences, and join when given a separator string extends one intuition ("repetition / combining") rather than inventing unrelated meanings.
- `~` meaning bitwise NOT on ints and execute on blocks is a mnemonic bridge ("invert/flip" vs "activate").
- Arbitrary overload would hurt: if `*` encrypted text on strings or deleted files on paths, code would be equally short but impossible to learn. Compactness only remains **expressivity** when programmers can predict behavior without memorizing disjoint cases.

**Overloading boundary gotcha:** `C` (code blocks) is a subclass of Python `list`, but `ev` checks `type(v) is list` / `type(v) is str` in builtins like `*` and `+` — exact type checks. So `{2*} {3*} +` returns a plain `list` and loses block-ness (verified `TypeError` in `Paradigm.md`). Type-overloaded compactness has sharp corners where implementation types leak through.

---

## 8. No escaping closures: an expressivity ceiling born of minimal syntax

A key lesson connecting syntax and expressivity: **what is syntactically cheap is not always semantically free.**

In Domus, `{ ... }` pushes a `C` token list. Because attaching an environment to every block value at creation time would require a closure object and allocation logic, Domus's blocks are cheap to create and compact to represent — `{ 2 * }` is literally three tokens stored in a list.

The trade-off (detailed with tested examples in [`Paradigm.md`](Paradigm.md)):

- Named blocks can read enclosing locals **while those locals' frames are active and reachable in `D[:i+1]`**.
- Blocks passed on the stack and run with `~` execute in the **execution site's scope chain** (dynamic scoping).
- Escaped blocks **cannot** retain captured local variables once out of scope (`KeyError`).

This means Domus gets **almost all day-to-day higher-order functional patterns** (`{ ... } M`, `T` folds, HOF `apply`, lazy `?`, composition) while **trading away the functional-programming closure idiom** (curried factory functions returning stateful closures like `makeCounter`).

The expressivity takeaway:

> Restricting first-class environments restricts certain forms of abstraction (stateful lexical closures) even when basic syntax (`{ ... }`, `~`, named variables) looks like a language that has them. Syntax alone cannot tell you a language's abstraction power — evaluation semantics complete the picture.

---

## 9. Implicit execution on lookup: expressivity win with an ergonomic tax

When `dbl` is a block, looking it up calls it immediately. This makes calling functions in Domus **shorter and cleaner** than in most languages:

```text
{ 2 * } :dbl 21 dbl U
# -> 42
```

There are no parentheses, no `call`, no `exec`. Named function calls look identical to loading constants: `w`, `h`, `cnt`, `step`, `show`.

The cost is that **a variable name's behavior depends on the runtime type of what it points to**:
- If `x` points to `5`, `x` pushes `5`.
- If `x` points to `{ 2 * }`, `x` runs it.

So to do the otherwise-obvious thing — pass a named function `dbl` to `M` as `[1 2 3] dbl M` — fails because `dbl` runs early. Programmers must learn a second pattern for *referencing* functions without *calling* them (`{ dbl }` wrapper, or storing blocks in a list/dict and fetching with `.`).

**Lesson:** Automatic execution trades **call-site compactness** against **uniform value semantics**. It is a good trade for a code-golf language where calls are frequent and pass-as-value is comparatively rare — and for that reason Domus's tests (`named_block_autocall_breaks_M`) now pin this behavior explicitly so it cannot silently change.

---

## 10. Syntactic simplicity is not cognitive simplicity

Domus's grammar is tiny, but reading minified Domus is harder than reading Python. For example, Snake's direction rejection line from `src/snake.dm`:

```text
nd 0 >= nd 2 + 4 % d = ! &
```

Tested with `d=0` (initial direction):

```text
0 :d _1 :nd nd 0 >= nd 2 + 4 % d = ! & U
# -> 0
```

```text
0 :d 1 :nd nd 0 >= nd 2 + 4 % d = ! & U
# -> 1
```

and its offset table (verify `w=24`):

```text
24 :w [1 w _1 0 w -] U
# -> [1, 24, -1, -24]
```

Notice `[1 w _1 0 w -]` looks like five items if you misread `w -` as two tokens — it is actually `w` followed by `-` (subtraction of `0` and `w` = `-w`), yielding **four** offsets `[1, 24, -1, -24]`.

This illustrates where complexity goes when syntax is removed:

| Syntax removed | Complexity relocated to |
|---|---|
| Function parentheses / commas | Tracking stack depth and order mentally |
| Operator precedence | Knowing token order and exact stack contents |
| Named arguments | Remembering which value sits where on the stack |
| Descriptive keywords | Remembering single-character glyph meanings |
| Local `let` bindings | Remembering `:name` upward-mutation rules |
| Explicit loop headers | Remembering `T` pushes items and `M` pops results |
| Explicit return values | Knowing what each block leaves behind on the stack |

**Conclusion from this trade-off:** Domus's readability is best measured not on the golfed `.dm` files, but on the **two-layer source model** the project uses:
- `src/*.dm`: human-readable spacing, descriptive lowercase variable names (`:w`, `:h`, `:g`, `:cnt`, `:step`, `:show`), and thorough `#` stack-effect comments — **zero cost in shipped bytes** because `minify.py` strips comments.
- `life.dm`, `snake.dm`, `lz.dm`: single-line, whitespace-minimized artifacts produced deterministically by `minify.py`.

That separation (human source → verified minifier → compact executable text) is one of the strongest answers Domus offers to the "golf code is write-only" objection.

---

## 11. Design ideas worth exploring further (analytical proposals, not implemented)

The following are open design proposals for exploring Domus's syntax–expressivity trade-offs further. **None are implemented in the repository.**

### 11.1 Separate authoring notation from execution syntax

Domus already demonstrates a two-stage pipeline:

```text
Readable Domus (src/*.dm: spaces, comments, descriptive names)
        ↓  minify.py (verified token-equivalence check)
Compact Domus (*.dm: minimal whitespace, comments stripped)
        ↓  domus.py
     Execution
```

A natural extension would be a higher-level compiler that lowers **human-oriented syntax** (descriptive multi-char identifiers, indentation or `end` markers, explicit stack-effect annotations, named parameters) into compact Domus:

```text
Human layer (hypothetical):
  fn double(x):
      return x * 2
  print(double(5))

    ↓  compiler lowering (stack-parameter conventions, short local names)

Compact Domus (executable today):
  { 2 * } :dbl 5 dbl U
```

This keeps the **execution language** tiny (so the interpreter stays at 4,480 bytes) while moving authoring ergonomics into a translator. It treats Domus's compact text as a **textual bytecode / concatenative IR**.

### 11.2 Minimum Description Length (MDL) framing for language design

A useful quantitative lens for comparing golf languages is to minimize the **joint description cost** of an interpreter plus a body of programs written for it:

```text
Total description length = |interpreter| + Σ |program_i written in that language|
```

Domus's current budget (bytes on disk, verified with `wc -c` at commit `8f26ff4`):

| Component | File | Bytes |
|---|---|---:|
| Golfed interpreter (stdlib Python only) | `domus.py` | 4,480 |
| Conway's Game of Life | `life.dm` | 253 |
| Snake | `snake.dm` | 441 |
| LZ77 (compress + decompress) | `lz.dm` | 335 |
| **Interpreter + 3 programs total** | | **5,509** |

*Caveats on interpreting this metric:*
1. This excludes the Python interpreter and standard library itself (Domus runs on Python's runtime, so total Kolmogorov-style description length must also account for the host environment when comparing against, say, C or bare-metal interpreters).
2. Application specs vary across languages (torus vs dead borders, random seed vs fixed pattern, interactive + headless vs batch, code pages vs ASCII) — raw byte comparisons are meaningful only with task parity (see [`PeerLanguages.md`](PeerLanguages.md)).

Under an MDL lens, adding a new builtin is a trade-off:
- If a general primitive costs **40 bytes** in `domus.py` but saves **15 bytes** across each of **10** common programs (150 bytes total), net description length drops by **110 bytes**.
- If it costs 40 bytes and only saves bytes on **one** benchmark (overfitting a special case), total description length *increases* and language generality worsens.

This explains why Domus's small general-purpose operator set beats golf languages with 200–1000 specialized builtins **when judged by interpreter + application combined size**, even though Domus's raw program bytes aren't the shortest possible for single standalone challenges. A rigorous MDL benchmark would evaluate any new primitive on a **held-out set of tasks** to avoid tuning the language to its own benchmarks.

### 11.3 Measuring three kinds of "complexity" separately

If Domus is studied as a language-design experiment, three quantities are worth tracking independently (conflating them hides what golf languages actually trade off):

1. **Syntactic/implementation cost** — grammar size, lexer complexity, bytes of `domus.py`, number of distinct builtins.
2. **Program description cost** — bytes, tokens, named bindings, and operators needed per algorithm.
3. **Cognitive/reconstruction cost** — maximum simultaneous stack depth, number of live implicit values, frequency of dynamic-vs-lexical surprises, and how long it takes a reader to modify a program safely.

Domus is remarkably strong at minimizing (1) and (2), and pays most of its cost in (3). Explicitly naming that third axis is what motivates good comments in `src/*.dm` and clear scoping rules in `LANGUAGE.md`.

---

## 12. Takeaways

1. **Eliminate redundant structure, not just characters.** Removing parentheses, keywords, precedence, and explicit returns does more for compactness than short names.
2. **Make code a first-class value with one literal syntax.** `{ ... }` serving functions, branches, loops, and callbacks eliminates whole grammar categories.
3. **Let semantics unify cases.** `?` handling both plain values and executable blocks removed the need for separate ternary-expression and if-statement forms — and immediately yielded the 2-byte `{42}` → `42` Life optimization.
4. **Design the lexer, not just the operators.** Disjoint character classes for commands (`A–Z`), variables (`[a-z]+`), and numbers (`\d+`, `_\d+`) let punctuation and case carry delimiter semantics, saving whitespace without ambiguity.
5. **Coherent overloading multiplies expressivity per symbol.** `*`, `/`, `+`, `~`, `.` do different things by type in ways readers can infer from concepts (repeat/join, split, not/run).
6. **Be honest about what minimal syntax trades away.** Domus's compactness costs cognitive stack-tracking and comes with sharp semantic boundaries (no escaping closures, dynamic `~` scope, upward `:name` assignment, non-popping differences vs GolfScript). Keeping readable `src/` alongside verified minified output is how Domus keeps those costs manageable.
