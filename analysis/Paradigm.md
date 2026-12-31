# Domus's Programming Paradigm and Functional Programming Capabilities

> **Scope:** Analytical notes on Domus's computational paradigm and functional-programming (FP) capabilities, verified against `domus.py` and `domus_reference.py` at git commit `8f26ff4` (`8f26ff4f138485e3185d2bd0be78a9d16e09cbb7`).
> **Companion references:** Full language specification in [`../LANGUAGE.md`](../LANGUAGE.md); syntax/expressivity discussion in [`Expressivity.md`](Expressivity.md); peer language comparison in [`PeerLanguages.md`](PeerLanguages.md).

Every Domus code block in this document is runnable as written via `python3 domus.py -e '<code>'` (or `domus_reference.py -e`). Lines beginning with `# ->` are Domus comments recording the verified output on **both** interpreters. Expected-error examples are marked with their verified exception type.

---

## 1. Summary verdict

**Does Domus have functional programming? Yes — functional programming is one of its strongest styles of expression.** First-class blocks, higher-order functions, map, fold, pure filter, function composition, recursion, mutual recursion, and lazy conditional branches are all real, tested features.

**Is Domus a purely functional language? No.** It is best classified as a **concatenative, multi-paradigm language** in the family of Forth, PostScript, Joy, and GolfScript, with these characteristics:

| Dimension | Classification | Evidence |
|---|---|---|
| Primary computation model | Stack-based concatenative | Tokens execute left to right on one global data stack `S`; juxtaposition composes functions. |
| Code as data | First-class code blocks (`{ ... }`) | Blocks are values (`C`, a subclass of Python's `list`), distinct from list literals (`[ ... ]`). |
| Evaluation strategy | Strict arguments, lazy block branches | Values and non-block branch expressions run before a builtin like `?`; only the chosen block branch is executed. |
| Variable scoping | Named blocks: lookup-relative lexical chain; inline/stack blocks: dynamic to execution site | `callcl` vs `evb` (detailed in Section 5). |
| Closures | **Non-escaping only** (no escaping lexical closures) | Block literals do not capture their creation environment. |
| Mutation | Mutable lists/dicts, mutable variables, impure I/O | `A` and `P` mutate in place; `:x` updates outer existing bindings; `H`/`@`/`K`/`U` perform side effects. |
| Tail-call optimization | **None** | Recursion uses Python call frames; practical ceiling is a few thousand nested calls. |
| Currying / partial application | No automatic currying; stack-based partial application | Pre-supplied operands stay on the stack for later blocks. |

---

## 2. Core FP capabilities — verified features

### Capability matrix

| Capability | Supported? | Domus mechanism | Notes / caveats |
|---|---|---|---|
| Anonymous functions | ✅ | `{ ... }` pushes a block onto the stack | Executed with `~` or by higher-order operators. |
| Named functions | ✅ | `{ ... } :name` stores block; `name` looks it up | Variable lookup **auto-executes** blocks (`callcl`). |
| First-class functions (as values) | ✅ with caveats | Blocks on the stack, or inside lists/dicts retrieved by `.` | Bare variable lookup auto-calls; wrap `{ f }` to pass a named function without calling it yet. |
| Higher-order functions | ✅ | `{ ~ } :apply ...`, `{ M } :maphof ...` | Receiving blocks travel on the stack or in collections. |
| Map | ✅ | Built-in `M` over lists, strings, or integer ranges | Runs body via `evb` in current scope and collects one result per iteration. |
| Fold / reduce | ✅ | `T` loop with an accumulator maintained on the stack | Invariant: one accumulator stays on the stack beneath each item pushed by `T`. |
| Filter | ✅ | Pure fold with list concatenation (`+`), or imperative accumulation | Pure version uses only new lists from `+` and lazy `?`. |
| Function composition | ✅ | Concatenation: `{ f g }` is `g ∘ f` | Cannot use `+` on two blocks (produces plain Python `list`, not `C`). |
| Partial application | ⚠️ Manual | Stack-based operand pre-loading | No automatic currying of functions. |
| Lazy control flow | ✅ (blocks) | `?` executes only the selected block branch | Plain non-block branch expressions are still evaluated eagerly. |
| Recursion / mutual recursion | ✅ | Self/mutual named function lookup | Limited to a few thousand nested calls (no TCO). |
| Escaping lexical closures | ❌ | — | Blocks carry no environment; see Section 5. |
| Tail-call optimization | ❌ | — | Deep recursion raises `RecursionError`. |
| Pure immutability / referential transparency | ❌ | — | Mutable collections, mutable variables, global RNG, I/O. |

---

## 3. Functional programming idioms — tested examples

### 3.1 Anonymous blocks and first-class block values

A `{ ... }` block pushes its token list as a value without executing. `~` executes the top block in the current scope (and acts as bitwise NOT on integers):

```text
5 { 2 * } ~ U
# -> 10
```

Blocks are list-backed values (`C`), so basic operations like `L` (length) work on them directly:

```text
{ 2 * } L U
# -> 2
```

Named functions take arguments and return results via the shared stack — there are no parameter lists and no explicit `return` keyword:

```text
{ 2 * } :dbl 21 dbl U
# -> 42
```

To pass a **named** function as data to a higher-order function, wrap its call in a fresh block `{ dbl }`. Bare `dbl` would execute during lookup before the higher-order function ever runs:

```text
{ 2 * } :dbl [1 2 3 4] { dbl } M U
# -> [2, 4, 6, 8]
```

Blocks stored in lists or dicts are **not** auto-executed when fetched with `.` (index). Retrieving with `.` pushes the block itself, and `~` runs it:

```text
10 [ {2*} {5+} ] 1 . ~ U
# -> 15
```

**Gotcha — wrong wrapper usage fails predictably.** Passing `dbl` without `{ ... }` to `M` evaluates `dbl` immediately during lookup, consuming the array underflow (`IndexError: pop from empty list` on both interpreters):

```text
{ 2 * } :dbl [1 2 3] dbl M U
# -> IndexError
```

### 3.2 Higher-order functions (HOFs)

A Domus function receives function arguments the same way it receives data arguments — on the stack — and runs them with `~` (apply) or `M`/`T`/`W`/`?` (structured application):

```text
{ ~ } :apply 21 { 2 * } apply U
# -> 42
```

```text
{ M } :maphof [1 2 3 4] { 10 + } maphof U
# -> [11, 12, 13, 14]
```

Because `~`, `T`, and `M` execute block tokens via `evb` in the **caller's current scope chain** (`D`), a block passed into a local helper can reference local variables that are active at the point of execution (dynamic scoping — see Section 5.2).

### 3.3 Map (`M`)

`M` accepts either a list/string or an integer `n` (where it iterates `0` to `n-1`). On each iteration it pushes the item, runs the body block, and pops one result into a new list:

```text
[1 2 3 4] { 2 * } M U
# -> [2, 4, 6, 8]
```

```text
5 { 2 * } M U
# -> [0, 2, 4, 6, 8]
```

The body must leave **exactly one** result on the stack per iteration.

### 3.4 Fold / reduce with `T` and a stack accumulator

There is no dedicated `reduce` keyword in Domus, but `T` is a general loop over `seq` (an integer `n` iterates `0..n-1`; a list or string iterates its items) that pushes each item onto the stack and runs the body in current scope. Keeping a single accumulator on the stack *beneath* the pushed item turns `T` into a fold:

```text
0 [1 2 3 4 5] { + } T U
# -> 15
```

```text
1 [1 2 3 4 5] { * } T U
# -> 120
```

Invariant to maintain: the accumulator must sit on the stack before the loop starts, and each iteration must leave exactly one updated accumulator on top of whatever else was on the stack before the loop.

### 3.5 Filter — pure fold vs. mutable accumulator

Domus has no built-in `filter` word. It can be written in two contrasting styles:

**Pure functional style** — fold starting from an empty list `[]`; each element becomes either a fresh singleton `[v]` or `[]`, combined with `+` (which returns a *new* list rather than mutating in place). `?` only executes the chosen branch block:

```text
[] [1 2 3 4 5 6] { :v v 2 % ! { [v] } { [] } ? + } T U
# -> [2, 4, 6]
```

**Imperative functional-hybrid style** — accumulate into a shared list `out` with `A` (append in place, which also pushes `out`, so drop with `;`):

```text
[] :out [1 2 3 4 5 6] { :v v 2 % ! { out v A ; } {} ? } T out U
# -> [2, 4, 6]
```

Pipelines compose naturally by placing `M` after a fold-filter — the intermediate value stays on the stack:

```text
[] [1 2 3 4 5 6] { :v v 2 % ! { [v] } { [] } ? + } T { 2 * } M U
# -> [4, 8, 12]
```

### 3.6 Function composition

In concatenative languages, **juxtaposition is composition**. If `f` and `g` transform stack values, `{ f g }` computes `g(f(x))`:

```text
{ 2 * } :f { 3 + } :g { f g } :comp 5 comp U
# -> 13
```

Do **not** try to build a composed function by concatenating two blocks with `+`. Domus's `+` uses Python list concatenation (`O.add`), which returns an ordinary `list` — losing the `C` block type tag, so `~` rejects it with `TypeError`:

```text
5 {2*} {3*} + ~ U
# -> TypeError
```

Also note that writing a block literal in two separate lookup forms differs: `{ f g }` is a single literal block containing calls to `f` and `g`, which works cleanly.

### 3.7 Partial application via the stack (no automatic currying)

Domus does not curry functions into unary chains. Instead, pre-supplied operands remain on the stack until a later block consumes them. Binary arithmetic operators pop `b` (top) then `a` (below) and compute `f(a, b)`:

```text
10 20 30 { + + } ~ U
# -> 60
```

For non-commutative operators, operand order is explicit:

```text
10 32 { - } ~ U
# -> -22
```

```text
32 10 { - } ~ U
# -> 22
```

### 3.8 Lazy conditional branches (`?`) vs. eager arguments

`?` takes `(cond then else -- )`. Only the chosen **block** is executed (via `ex` → `evb` in current scope, or pushed directly if it is a plain non-block value). Untaken blocks are never run, so branches can contain unsafe operations safely:

```text
1 { 42 } { 1 0 / } ? U
# -> 42
```

By contrast, plain non-block expressions are evaluated **before** `?` consumes them. Pushing `1 0 /` directly on the stack for a branch evaluates it eagerly and raises `ZeroDivisionError` even though `cond` is truthy:

```text
1 { 42 } 1 0 / ? U
# -> ZeroDivisionError
```

Function arguments are similarly **strict**: a block `{ f }` passed to a named function is pushed without running until the function uses `~`, `M`, or a named call inside it — but ordinary expressions producing data on the stack run before the call.

### 3.9 Recursion and mutual recursion

Named function lookup gives natural recursion and mutual recursion. Using explicit parameter pop names like `:n` inside each function avoids clashing with outer names:

```text
{ :n n 1 > { n n 1 - fact * } { 1 } ? } :fact 6 fact U
# -> 720
```

```text
{ :n n 0 = { 1 } { n 1 - odd } ? } :even { :n n 0 = { 0 } { n 1 - even } ? } :odd 10 even U
# -> 1
```

**No tail-call optimization (TCO).** Every Domus function call recurses through Python (`ev` → `callcl` → `ev` → `?` handler → `ex` → `evb` → `ev` ...), consuming multiple Python stack frames per Domus call. Although `domus.py` sets `sys.setrecursionlimit(20000)`, one iteration does not equal one Python frame. Both interpreters fail with `RecursionError` well below that setting (for the loop below, `3000` succeeded on both and `10000` fails on both in this environment; the exact threshold depends on the Python build and call path and can differ between `domus.py` and `domus_reference.py`):

```text
{ :n n 0 = { 0 } { n 1 - tail } ? } :tail 10000 tail U
# -> RecursionError
```

For deep loops, use `W` (while) or `T` (iteration) with explicit variables or stack accumulators instead of recursion — this is how `life.dm`, `snake.dm`, and `lz.dm` run loops.

---

## 4. Why Domus is not a purely functional language

Functional pipelines coexist in Domus with strong imperative primitives:

1. **Mutable reference-typed lists and dictionaries.** Two variables can refer to the *same* underlying collection. Mutating it through `P` (`coll key val P`, which returns `coll`) or `A` (`coll val A`, returns `coll`) is visible through all aliases:

   ```text
   [1 2] :a a :b a 0 9 P ; b U
   # -> [9, 2]
   ```

2. **Strings are immutable; lists concatenation creates new lists.** String `+` builds a new string; list `+` builds a new list. Pure transformations mix with mutable objects:

   ```text
   "hi" :s [1] :l s "!" + U l 9 A U s U l U
   # -> hi!
   # -> [1, 9]
   # -> hi
   # -> [1, 9]
   ```

3. **Upward-mutating assignment (`:name`).** `:x` searches the active scope chain from innermost to outermost and **updates the first existing `x` it finds** (which may be a global). It creates a new local binding **only if `x` exists nowhere on the current chain**:

   ```text
   1 :x { 2 :x } :f f x U
   # -> 2
   ```

   If `x` is a global board width (as `w` is in both `life.dm` and `snake.dm`), assigning `:w` inside a helper clobbers the global:

   ```text
   20 :w { 99 :w } :f f w U
   # -> 99
   ```

   Conversely, a brand-new variable created inside a function lives only in that call's local frame and disappears when the function returns:

   ```text
   { 5 :newname } :f f newname U
   # -> KeyError
   ```

   **Safe naming convention for FP-style helpers:** give local parameters and scratch variables names that are distinct from globals and outer locals (or use stack operands directly). Verified contrast:

   ```text
   20 :w { :ww ww 2 * } :twice 7 twice U w U
   # -> 14
   # -> 20
   ```

4. **Side-effecting I/O and RNG.** `H`/`@` read and write files/streams, `U`/`V` write stdout, `K` reads keyboard input, `Q` exits the process, `D` (random integer) mutates global PRNG state seeded by `X`.

---

## 5. Closures and scoping — the most important semantic distinction

Earlier versions of `LANGUAGE.md` and `README.md` claimed "true lexical closures" that could read and update enclosing variables after the outer function returned. **That was not true of the interpreter**, and the documentation has since been corrected to match verified behavior.

The exact model has two execution mechanisms with different scope chains.

### 5.1 Mechanism A — named variable lookup of a block (`callcl`)

In `domus.py`, when `ev` encounters a variable name `t` bound in scope-chain entry `D[i]` to a block `v`:

- It constructs `F([v] + D[:i+1])` and calls `callcl(...)`.
- `callcl` saves the current scope chain `D`, replaces `D` with `v`'s captured-at-lookup list `v[1:] = D[:i+1]` plus one new `{}` local dict, runs `ev(v[0])`, and restores `D` in `finally`.
- The `F` closure object is **immediately executed inside lookup**. It is never pushed onto the stack `S` and never stored in a variable.

**Consequence 1 — non-escaping local functions work.** If `outer` binds `:inner` in its own local frame, `inner` is found at `i` corresponding to `outer`'s local dict, so `D[:i+1]` includes `outer`'s active local dict. `inner` can read `y`:

```text
{ 10 :y { y U } :inner inner } :outer outer
# -> 10
```

This even works through intermediate calls, and a closer scope's binding shadows an outer one (`nearest match` on the chain):

```text
{ 10 :y { y U } :inner { 20 :y inner } :mid mid } :outer outer
# -> 20
```

**Consequence 2 — escaping blocks do NOT retain their defining frame.** Block literals `{ ... }` push a plain `C` value that holds **only tokens, no environment**. The chain `D[:i+1]` is reconstructed at the moment of lookup from the **caller's currently active scopes** up to where the variable was found.

If an inner block is assigned to a pre-existing global variable (`0 :inner`), its binding now lives at global index `i = 0`. When `inner` is called, the chain is `D[:1] = [global]` plus one fresh local frame — **it does not include `outer`'s local frame, even if `outer` is still running**:

```text
0 :inner { 10 :y { y U } :inner inner } :outer outer
# -> KeyError
```

Calling it after `outer` returns fails for the same reason:

```text
0 :inner { 10 :y { y U } :inner } :outer outer inner
# -> KeyError
```

The same happens if the block escapes into a global list and is run later with `~` after the defining frame is gone:

```text
[] :lst { 10 :y lst { y U } A ; } :outer outer lst 0 . ~
# -> KeyError
```

A stateful counter closure (`{ 0 :n { n ) :n n } :next ... }` escaping via a global) fails with `KeyError: 'n'` for the same reason.

**Summary statement:** *Domus does not support escaping lexical closures that retain their defining activation.* Non-escaping local named functions behave lexically relative to **where the block variable is found in the current chain**, not where the `{ ... }` text was written.

### 5.2 Mechanism B — executing block values with `~`, `?`, `T`, `M`, `W` (`evb`)

`~` on a block, the chosen block branch of `?`, and the bodies (and loop conditions) of `T`, `M`, and `W` execute through `evb(b)`:

```python
def evb(b): ev(b[0] if type(b) is F else b)
```

`evb` does **not** modify `D` and pushes **no** new local frame. The block's tokens run **in the scope chain that happens to be active at the moment of execution**.

**Consequence 3 — stack/list blocks passed into a helper are dynamically scoped to the execution site.**
If a caller passes `{ y }` on the stack into a function that has its own local `y = 100` and executes `~`, the block sees `y = 100` from the executing scope — not the creator's `y`:

```text
{ 100 :y ~ U } :app { 10 :z { y } app } :caller caller
# -> 100
```

If the executing scope has no local `y`, lookup continues outward to `global` (`7`) — not to the caller's local `z`:

```text
7 :y { ~ U } :app { 10 :z { y } app } :caller caller
# -> 7
```

Similarly, `~` on an inline block runs with the current locals, so `:x` inside `~` can modify the surrounding variable:

```text
1 :x { 2 :x } ~ x U
# -> 2
```

For `M` (map) — inline bodies in the defining scope see that scope's locals, but a block passed on the stack into a **global** higher-order function does not see the caller's locals, because the HOF's own scope chain is `[global, hof_local]`:

```text
{ 10 :y [1 2 3] { y + } M U } :caller caller
# -> [11, 12, 13]
```

```text
{ M } :maphof { 10 :y [1 2 3] { y + } maphof U } :caller caller
# -> KeyError
```

### 5.3 Summary table of scoping rules

| How a block runs | Helper | Scope chain during execution | Fresh local frame? | Auto-calls nested `C` values in locals? |
|---|---|---|---|---|
| Named variable holding a block (`f`) | `callcl` | Active `D[:i+1]` (current scopes up to and including where `f` was found) + 1 new `{}` frame | Yes | Yes (any block-valued local variable also auto-calls on lookup) |
| Non-block variable (`x`) | `ev` lookup | No execution — value pushed | No | — |
| Block on stack run with `~` | `evb` → `ev` | Unchanged current `D` | No | No (nested literals push as values) |
| Chosen block branch of `?` | `ex` → `evb` → `ev` | Unchanged current `D` | No | No |
| Bodies / conditions of `T`, `M`, `W` | `evb` → `ev` | Unchanged current `D` | No | No |
| Block fetched from list/dict with `.` then `~` | `evb` → `ev` | Unchanged current `D` (`.` itself never executes the block) | No | No |

---

## 6. Practical recommendations for writing functional-style Domus

1. **Default to pure stack pipelines for local transforms.** Prefer `M` (map), `T` with stack accumulators (fold), `+` list concatenation (new lists), and `?` value/branch selection over in-place mutation of shared structures. See `src/life.dm`'s `step` (`{ n { ... } M } :step`), which maps over `0..n-1` into a fresh grid list rather than mutating cells mid-pass.
2. **Use named local blocks for non-escaping helpers inside a function.** They get a fresh local frame on each call and can read enclosing locals as long as those frames are active and the variable is found in a local frame.
3. **Wrap named functions as `{ f }` when passing them to higher-order functions.** Never pass bare `f` expecting it to arrive as a block value, and never rely on `+` to concatenate blocks.
4. **Assume stack-passed blocks use execution-site (dynamic) scoping.** Design HOFs around explicit stack-passed arguments (`10 { ... }`) rather than implicit variable capture from the caller.
5. **Keep helper parameter names distinct from globals.** Because `:x` updates existing outer bindings, using `:w` or `:h` inside a function will overwrite board width `w` or height `h`. Choose names like `:ww`, `:p`, `:idx` or pass values on the stack.
6. **Prefer `W`/`T` loops over deep recursion.** Recursion is fine for shallow trees, small factorials, or algorithmic structure, but deep or unbounded iteration belongs in `W` or `T`.
