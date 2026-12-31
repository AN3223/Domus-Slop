# Conway's Game of Life on a 20x16 torus in Domus.
# Globals: w = 20 board width, h = 16 board height, n = w*h = 320 cells,
#          g = flat list of n cells (each 0 = dead, 1 = alive), indexed as y*w + x.
# Seed RNG (default seed 42, or args[1]) and generate 320 random cells.
# Stack effect ( -- ): all setup stores into globals; the stack is left empty.
20 :w 16 :h w h * :n
# args L -> length of the command-line argument list (after the program name).
# ? is a value branch: its condition, then-branch and else-branch are plain values.
# Non-block values are pushed, NOT executed, so `42` works exactly like `{ 42 }`
# here (a block would be called; a plain int is just left on the stack for X).
# `args 1 . I` = args[1] as an int (only runs when args are non-empty);
# X seeds the RNG with 42 or that value.
args L { args 1 . I } 42 ? X
# ( -- ) n { ; 2 D } M builds a list of n random bits:
# M maps the block over 0..n-1, pushing each index k; `;` drops k, `2 D`
# is random.randrange(2). The resulting list is stored in global g.
n { ; 2 D } M :g

# cnt ( x y -- sum3x3 ): 3x3 neighbourhood sum (including centre) around (x,y).
# Stack order on entry: x below y (step pushes `k w %` = x, then `k w /` = y).
# Locals: y and x are the cell coordinates, c is the accumulator, i/j are
# the dy/dx loop offsets. Reads globals h (height), w (width), and g (grid).
# :y :x 0 :c pops y, then x, then sets c = 0 in the current locals frame.
# `3 { ... } T` runs the block three times; each iteration pushes its index
# (0,1,2), stored as :i (outer) and :j (inner). The inner body computes:
#   y i 1 - + h + h %   -> (y + i - 1 + h) % h   : wrapped row (torus)
#   * w                 -> row * w                : flat row start
#   x j 1 - + w + w % + -> + (x + j - 1 + w) % w  : wrapped column
#   g \ .               -> g[flat index] (the `\` inserts g under the index;
#                           '.' indexes into the grid list)
#   c + :c              -> add that cell to the accumulator c
# After the nested T loops, `c` leaves the 3x3 total (including the centre,
# which step subtracts below).
{ :y :x 0 :c
  3 { :i 3 { :j y i 1 - + h + h % w * x j 1 - + w + w % + g \ . c + :c } T } T
  c
} :cnt

# step ( -- ): replace global g with one Life generation (B3/S23).
# `n { ... } M` maps over every flat cell index k = 0..n-1 and collects the
# results into the new grid list, which :g stores back into the global.
# Per cell: `k w /` = y (k // w), `k w %` = x, so `k w % k w / cnt` calls
# cnt(x, y) -> 3x3 sum; `g k .` reads the current cell (live = 1); `-` subtracts
# it, giving the 8-neighbour count; `:c` stores it in local c.
# `c 3 =` = (c == 3), `c 2 = g k . &` = (c == 2 and cell alive), `|` ORs them
# into 0/1 for the next state (exactly B3/S23).
{ n { :k k w % k w / cnt g k . - :c c 3 = c 2 = g k . & | } M } :step

# show ( -- s ): render the grid as an h-line string; does not touch globals.
# Outer `h { :r ... } M` maps rows r = 0..h-1 into a list of strings.
# Inner `w { :q ... } M` maps columns q = 0..w-1: `g r w * q + .` is g[r*w+q],
# and `35 46 ?` selects 35 ('#') for live / 46 ('.') for dead as an integer.
# `B` converts that list of character codes into one string per row.
# `"\n" *` joins the h strings with newlines: in Domus, list * string =
# string.join(list). Leaves the final rendered string on the stack.
{ h { :r w { :q g r w * q + . 35 46 ? } M B } M "\n" * } :show

# Entry dispatch. `args L` pushes the argument count as a truthy/falsy value:
#   non-empty args -> headless branch: args[0] as an int is the generation
#   count N; `T` repeats `{ ; step :g }` N times (drop the index, advance g),
#   then `show V` prints the final grid once.
#   no args -> interactive branch: W takes `({cond} {body} -- )` with cond
#   pushed first and body on top; here cond is `{ 1 }` (always truthy) and
#   body is `{ G show V step :g ... }`. W runs cond (pops its result), and
#   when truthy runs body. Each frame: G clears the terminal, `show V`
#   renders, `step :g` computes the next grid into global g, `K` reads a key
#   non-blockingly, `"q" = { Q } {} ?` exits cleanly if q was pressed, and
#   `80 Z` sleeps 80 ms.
# Headless mode: life.dm N SEED  -> run N generations, print grid once.
# Interactive mode: life.dm       -> animate (~80ms/frame); press q to quit.
args L
  { args 0 . I { ; step :g } T show V }
  { { 1 } { G show V step :g K "q" = { Q } {} ? 80 Z } W } ?
