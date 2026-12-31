# Open Research Questions About Domus

> **What this file is:** A collection of open questions about Domus as a language, together with what different answers to them would imply. Nothing here is a task list or a schedule — none of these questions needs to be answered for Domus to work as it already does.
> **What this file is not:** Verified facts live in [`Paradigm.md`](Paradigm.md), [`Expressivity.md`](Expressivity.md), [`PeerLanguages.md`](PeerLanguages.md), and [`ProjectStatus.md`](ProjectStatus.md), and the language specification is [`../LANGUAGE.md`](../LANGUAGE.md). Facts are mentioned here only where they frame a question.

---

## 1. Primitives and expressive power

Domus implements a compact set of primitives (`domus.py` is 4,480 bytes, with 55 entries in its builtin table `B` plus special-cased `:` and `:name`). How much of its expressivity comes from that particular selection — versus from how those primitives combine — cannot be read off the byte counts alone.

### 1.1 Which primitives are doing the real work?

Removing a convenience primitive does not remove its capability — it only increases the number of tokens needed to express it. Asking which builtins are truly load-bearing therefore means asking how costly their absence is in idiomatic code, not merely whether an equivalent program can still be written. That can be tested by implementing removed builtins out of surviving ones (for example, expressing `M` map in terms of `T` and stack accumulation, or `Y` sum via a `T` fold) and measuring the size and readability penalty on real programs.

If only a small kernel turns out to be genuinely load-bearing, then Domus's language is smaller than its builtin table suggests: its expressive core would be a compact algebraic basis, with most of `B` acting as a library of abbreviations. If, instead, many builtins are individually non-essential yet collectively painful to live without — each awkward to emulate in a few tokens — then Domus's strength lies in **curating a specific interface layer**, where the whole is greater than any minimal basis of it.

### 1.2 When does adding a primitive help the language as a whole?

A new builtin has two prices: the bytes it adds to `domus.py`, and the conceptual weight of one more symbol or overload rule to remember. The interesting candidates are primitives that compress *recurring patterns* — for instance, a fold primitive replacing the "initialize accumulator on stack, loop with `T` keeping exactly one accumulator, read result" idiom — rather than primitives tailored to a single task.

If primitives that capture these recurring patterns also shorten programs on **tasks they were not designed for**, then Domus's interpreter could grow slightly while its effective expressive power grows faster — the signature of a primitive that taps into shared structure across algorithms. Conversely, if most apparent savings vanish on held-out programs and only pay off on Life, Snake, and LZ77, that would show the current builtin set was fitted to its applications. Neither outcome is bad, but they imply very different things: the first favors expanding the primitive set, while the second argues for leaving the interpreter frozen and treating new solutions as opportunities for clever combination rather than new instructions.

### 1.3 Is `C`'s relationship to `list` a limitation or an opportunity?

In Domus, a code block (`C`) is implemented in Python as a subclass of `list`, while `+` checks `type(a) is list`. Concatenating two blocks with `+` therefore produces an ordinary Python `list`, which `~` refuses to execute (`TypeError`).

Treated as an implementation leak, the clean mental model is simple: blocks are code values, lists are data values, and composition happens by writing a wrapper block `{ f g }`. Every source of confusion disappears if `+` on blocks is simply avoided, and `Paradigm.md` and `LANGUAGE.md` already document this rule.

But there is a more ambitious reading worth considering: **what if programs were intentionally first-class token sequences that could be concatenated, sliced, and re-tagged into executable blocks?** That would open a clean form of metaprogramming by value — constructing new functions from old ones by sequence algebra rather than only by textual nesting. It would also pull Domus toward a richer dynamic-programming model (closer to Underload or Lisp macros over lists) and away from its current small, predictable core. Exploring that tension clarifies which kind of language Domus actually wants to be.

---

## 2. The stack, variables, and cognitive cost

Domus moves fluidly between implicit stack flow and named variables. Small expressions tend to stay on the stack; stateful helpers and grids rely on names. What drives that division — and whether it is the right one — is not obvious.

### 2.1 Where is the boundary between "flowing data" and "named state"?

In Snake's collision check, `np n / ! np w % hd w % - :u u u * 2 < & q np F ) ! &`, the intermediate offset gets a name (`:u`) and is immediately read twice (`u u *`), while `hd` and `np` are also named and the final boolean chain stays on the stack. That mix looks intuitive in hindsight, yet there are no hard rules forcing it.

If a small set of structural heuristics — such as "give a value a name when it is read more than once or consumed more than a few tokens later, otherwise leave it on the stack" — predicts good Domus style reliably, then maintainability becomes teachable through simple guidelines rather than intuition built from golfing. If instead two programmers naturally draw the boundary in different places with similar success, that would suggest Domus supports genuine stylistic dialects: a more stack-oriented style for golf and a more nominal style for structure, neither strictly better.

It is also worth asking whether peak live stack depth predicts comprehension difficulty at all. If stack depth correlates weakly with how hard a snippet is to understand, then cognitive cost probably comes more from **type-dependent behavior and scope surprises** than from juggling values on a stack — which would redirect attention away from stack-minimizing golf tricks and toward clearer naming and operator conventions.

### 2.2 How much of Domus's behavior is inferred from type rather than syntax?

A variable lookup `x` either pushes a value or calls it depending on whether its value is a block. `?` either executes a block or pushes a plain value. `~` either runs a block or takes bitwise NOT. `*` multiplies, repeats, or joins a list with a separator.

If confusion clusters in just two or three places — block auto-call on lookup being the prime suspect, followed by `C` losing its block type under `+` — then a few firm local conventions eliminate most of the guessing: always wrap function values as `{ f }` when passing them, always compose with `{ f g }`, and treat `.` retrieval plus `~` as the explicit way to run blocks stored in collections. Under that outcome, Domus's polymorphism is mostly an asset, costing only a short adjustment period.

If, on the other hand, even experienced readers regularly have to trace runtime types mentally to follow ordinary expressions, then type-directed polymorphism is imposing a real **working-memory tax** at every token. In that case, Domus's polymorphism would be best understood as a *golfing* optimization — reducing character count by merging distinct operations into one glyph — whose expressivity in any human sense is lower than its byte counts make it appear.

---

## 3. Scoping and the shape of abstraction

Domus has two ways to run a block: named variable lookup (`callcl`, which builds `D[:i+1]` plus a fresh local frame) and execution-site evaluation (`evb`, used by `~` and the bodies of `?`, `T`, `M`, and `W`, which runs in the current scope without a new frame). This gives non-escaping local functions that behave lexically, stack-passed blocks that behave dynamically, and escaping closures that do not capture their defining environment.

### 3.1 Does Domus lose much by not having escaping closures?

Theory tells us what breaks — factory functions returning stateful closures, curried functions capturing their arguments — but not how often idiomatic Domus would actually want those patterns if written from scratch.

If stack-passed arguments and explicit mutable state (lists and dicts passed by reference) handle nearly every realistic program cleanly, then Domus's non-closure model is a quiet triumph of economy: blocks stay trivially small (`{...}` is just a token list) and the interpreter avoids environment-capturing machinery with little practical loss. That would make Domus an interesting existence proof that much of everyday higher-order programming does not strictly require lexical closures.

If, however, natural problem formulations repeatedly hit walls — event handlers that want private state, iterators built from combinators, higher-order utilities returning specialized functions — then capturing environments is a genuine expressivity boundary rather than an inconvenience. Even then, the implication wouldn't automatically be to change `{...}` (whose current cheap, scope-free behavior is what makes inline loops and branches work); it would more likely mean a *separate, explicit* closure-construction form is conceptually cleaner than retro-fitting closures onto every block.

### 3.2 Why do named and stack-passed blocks obey different scope rules?

When a block sits in a local variable `inner`, calling `inner` gives it its own local frame scoped relative to where `inner` was found. When the *same* block travels on the stack and is invoked with `~`, it runs directly inside the caller's scope and sees the caller's locals.

If programmers mostly want two clean regimes — isolated local bindings inside named helpers, shared mutation inside inline loop and branch bodies like `{ k :w }` inside a `?` — then Domus's split is principled, and the only cost is explaining that **where a block lives** (variable binding vs. stack value) determines its scope semantics. That explanation belongs at the center of teaching Domus, since it explains behaviors that otherwise look contradictory.

If instead the split causes subtle bugs when a helper block gets refactored — say, moving an inline block into a local variable so it can be reused, and suddenly discovering it no longer sees the same locals — then the real lesson is about **referential transparency of code**: two syntactically identical `{...}` literals can denote different computational behavior depending on how they are reached. That is a sharp illustration of why Lisp/Scheme went to great lengths to make closures lexical everywhere, and a concrete trade-off Domus embodies in miniature.

---

## 4. Information theory and description length as lenses on Domus

Information theory offers tools for asking whether Domus's compactness is structural or superficial. Each tool measures something specific, and each has its own blind spots.

### 4.1 What would Shannon entropy and conditional entropy reveal about Domus source?

One can measure character entropy and token entropy — and, more revealingly, conditional entropy $H(t_i \mid t_{i-1})$ — over Domus programs, both on the shipped `.dm` files and on a broader sample. It is important to keep three layers apart when doing so: raw ASCII characters on disk, lexer tokens from `domus.L`, and abstract semantic operations.

If Domus tokens remain relatively unpredictable given their predecessors, that would suggest most tokens carry independent computational content — supporting the idea that Domus's density comes from **semantic density** (small commands doing a lot of work) rather than merely omitting whitespace. If instead bigram and trigram predictability is very high — particular short sequences like stack setup, index arithmetic, or `:x` bindings recurring constantly — that would imply there is substantial **idiomatic redundancy** left to compress, whether through recurring block macros or new combinators.

Any such result needs its caveat attached: entropy measures **compressibility under a statistical model**, never readability or computational power. Random bytes have maximal entropy and zero value; clean idiomatic Python has lower character entropy than obfuscated Python and far higher usefulness. Entropy is informative about Domus only when interpreted alongside structure and meaning.

### 4.2 What belongs in a Minimum Description Length budget?

Minimum Description Length (MDL) proposes comparing languages by minimizing a combined cost:

$$\text{Total description length} = L(\text{language implementation}) + \sum_i L(\text{program } i \text{ written in that language})$$

The deepest question this formula hides is what goes into each term — and the choice can reverse the ranking of languages.

The first decision is **host runtime accounting**. `domus.py` costs 4,480 bytes of Python. If Python itself is treated as free (the shared host environment), Domus compares very favorably against languages needing C, Rust, Java, or Haskell runtimes. If the host runtime's cost is included, Domus inherits the weight of the Python interpreter, and a tiny C interpreter like a Forth might look far cheaper. Neither convention is right or wrong, but results must state which one is being used — comparing Domus's 4,480-byte Python script against a compiled C interpreter's *source* without noting host sizes compares two different layers of stack.

The second decision is **corpus choice** — whether $\sum L(\text{program } i)$ is measured on Life, Snake, and LZ77 (the programs Domus's builtins grew up with) or on unseen tasks chosen independently. Measuring on the three shipped programs measures **in-sample fit**: it is unsurprising that a language's own benchmarks fit it well. If a builtin shows net savings on **held-out tasks** exceeding its byte cost in the interpreter, that is genuine evidence of general expressive value — a primitive that compresses patterns found across computing. If in-sample savings are large and held-out savings are near zero, then Domus's elegance is partly *bespoke* to its chosen demonstrations, and claims about its general-purpose expressivity should be correspondingly modest.

### 4.3 At which layer does Domus's compression actually happen?

It helps to separate three kinds of compression when looking at a 253-byte `life.dm`:

1. **Text-layer compression:** eliminating spaces via character-class tokenization (`argsL` splitting into `args` and `L`, `16*w` needing no spaces), short variable names (`w`, `h`, `g`), single-character commands (`U`, `V`, `M`, `T`).
2. **Token-layer compression:** having each token express more computation through type overloading (`*`, `/`, `+`, `~`), `M` implicitly supplying iteration values, `?` serving values and blocks alike, and `{}` needing no keywords.
3. **Algorithm-layer compression:** choosing a flat list indexed `y*w + x` on a torus with modular arithmetic instead of nested rows, summing a 3×3 neighborhood in two `3 { ... } T` loops and subtracting self instead of special-casing eight neighbors, representing the snake body as a list of flat cell indices with head last.

If the dominant savings turn out to be **algorithm-layer choices** — compact data representations and clever arithmetic encodings — then Domus is best understood as a showcase for *algorithmic economy made accessible*, rather than proof that its grammar is uniquely magical. If token-layer choices (overloading and implicit stack plumbing) dominate, then Domus's specific concatenative design is doing the heavy lifting. And if most savings are text-layer, then Domus's semantics are closer to an ordinary small language in tight typography, and its main legacy would be its **lexical engineering** and minifier discipline. Measuring the same algorithm written in progressively more literal Domus idioms (first verbose named structure, then idiomatic loops, then minified) would cleanly separate these three contributions.

### 4.4 Kolmogorov complexity and Huffman coding: where do they help and where don't they?

Two famous concepts frequently come up in code-golf contexts, and both have sharp boundaries.

**Kolmogorov complexity** — the length of the shortest program producing a given output on a fixed universal machine — gives theoretical meaning to "shortest possible program," but it is **uncomputable** and depends on the reference machine. A 4,480-byte Python interpreter running on Python adds a large constant to the machine model compared with a minimal Turing machine; in asymptotic theory that constant vanishes, while in golf it is the whole budget. The practical implication is that Domus byte counts are **upper bounds on one particular program's description length under one machine**, never measurements of intrinsic algorithmic complexity. Two radically different algorithms for the same problem can have very different Domus lengths, and neither tells us the Kolmogorov complexity of the output.

**Huffman coding** asks how many bits Domus tokens would take under an optimal prefix code given their observed frequencies, compared with one byte per ASCII character. If the theoretical Huffman token stream is only modestly smaller than minified ASCII, then Domus's byte counts are already near the information-theoretic floor of its token stream — and encoding tricks like custom code pages would gain little. If Huffman packing were dramatically smaller, that would quantify **how much of Domus's byte count is spent buying human readability, source diffability, and plain-ASCII tool compatibility** rather than computation. Either way, it separates *information content* from *representation format*, which is especially useful when comparing Domus's plain ASCII against Jelly or 05AB1E's packed single-byte code pages.

---

## 5. Comparing Domus fairly with other languages

Cross-language comparisons repeatedly show that a byte count without its context is close to meaningless.

### 5.1 How much of Domus's performance comes from its language core versus its environment?

Domus bundles several distinct things: a concatenative block-and-stack core, self-delimiting ASCII lexing, local variable scoping, dictionaries, Latin-1 byte strings, and built-in interactive terminal and file I/O (`K`, `G`, `Z`, `H`, `@`).

When Domus produces compact solutions on non-golf-specific tasks, how much credit belongs to its **expression semantics** versus its **built-in I/O environment**? If Domus shines mainly on interactive terminal programs while looking ordinary on pure batch algorithms, its core insight is *pragmatic self-containment*: packing enough standard I/O into a tiny interpreter that complete games and tools fit in a few hundred bytes. That is a valuable systems-design contribution, distinct from syntax design. If Domus also holds its own on pure, I/O-free tasks with identical specs against GolfScript or CJam under matched encodings, then its core semantics — popping assignments, scope chains, `?` over values and blocks, `M`/`T` ergonomics — genuinely carry their own weight. Separating pure batch benchmarks from interactive benchmarks is the only way to tell these apart.

### 5.2 Is the gap to array languages a gap in paradigm or in vocabulary?

Languages like J, APL, Jelly, and K routinely express numeric and grid algorithms in a fraction of Domus's characters, partly through matrix-rotation and neighborhood built-ins and partly through custom single-byte code pages.

Is that gap fundamentally **paradigmatic** — whole-array rank-polymorphic operations versus sequential scalar stack flow — or is it partly **vocabulary** (Domus lacking a few general sequence primitives like windowed neighborhoods, zip-with, or rotate)? If the gap persists even after giving Domus a handful of generic sequence combinators, that confirms a clean philosophical divide: sequential stack composition and parallel array composition are two different ways of thinking, and Domus's identity belongs firmly to the former. Conversely, if a small number of general collection primitives closes much of the gap at modest interpreter cost, that would reveal that Domus's sequential model is capable of far more compact array algorithms than `life.dm` alone demonstrates — without needing to turn Domus into APL.

---

## 6. Human factors and two-layer languages

Domus already maintains two representations of each program: readable `src/*.dm` with comments and spacing, and minified `*.dm` files verified token-identical by `minify.py`.

### 6.1 How far can separating authoring syntax from execution syntax go?

If a programmer writes descriptive, named-parameter, well-spaced source that compiles down into compact Domus — with `domus.py` itself remaining untouched — how much of Domus's readability problem dissolves?

If the resulting programs are dramatically easier to read, write, and modify, then most of Domus's "write-only" reputation comes from **surface notation and naming**, not from its execution model — supporting the view of Domus as a compact textual intermediate representation or bytecode for a pleasant higher-level authoring language. If programs still feel hard to follow once names and formatting are generous, then the difficulty lies deeper, in **stack-effect reasoning across nested abstractions** itself. That outcome would say something fundamental about concatenative programming: stack-based composition is extraordinarily economical for small pipelines and kernels, but wants either strict discipline or richer named plumbing (local bindings, point-free combinators with clear stack contracts) as programs grow.

### 6.2 At what scale does Domus shift from feeling like a notation to feeling like assembly?

Domus already feels like a high-level language in some places (bignums, dictionaries, `M` maps over literals, lazy `?` branches) and like an assembler in others (single-character instructions, explicit `:`, `;`, `\`, `$` stack manipulation, manual byte-string encoding).

As programs grow beyond the size of `snake.dm` (441 B) or `lz.dm` (335 B), which character dominates? If stack juggling and implicit state overwhelm structure early, Domus's natural home is **small, self-contained computational artifacts** — where its interpreter-to-application size ratio is extraordinary and its compactness is an unmixed blessing. If large programs can be factored into many small, well-named helper blocks with narrow stack interfaces and stay comprehensible, then Domus is closer to a genuinely general-purpose small language whose notation happens to be terse. Answering this honestly would also set realistic expectations for anyone choosing Domus for a new project rather than for a golf challenge.

---

## 7. Habits worth carrying into any of these investigations

When exploring questions like these, a few working principles help keep results trustworthy:

- **Verify semantics on both interpreters.** `domus.py` is heavily golfed and `domus_reference.py` is written for clarity. Behaviors on which they agree are much likelier to be language semantics rather than golfing accidents.
- **Keep three kinds of statements visually distinct in prose:** verified runtime behavior (with a runnable snippet or commit reference), external reported benchmarks (with link, task spec, and code-page/byte convention stated), and interpretations or hypotheses (entropy expectations, rubrics, hunches about what generalizes).
- **Choose task corpora and specs before testing primitives.** In code golf especially, small task details — torus vs. dead border, interactive vs. batch, seeded RNG vs. fixed pattern — swing byte counts dramatically, so choosing benchmarks after seeing results invites confirmation bias.
- **Run experimental language variants outside the main tree.** Keeping hypothetical builtins or parser changes in scratch copies preserves `domus.py`'s 4,480-byte budget and its clean test baseline so that comparisons over time remain apples-to-apples.
