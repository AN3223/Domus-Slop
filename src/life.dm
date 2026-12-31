# Conway's Game of Life on a 20x16 torus in Domus.
# Board: w=20, h=16, n=w*h=320; g = flat list of 320 cells (0 or 1).
# Seed RNG (default seed 42, or args[1]) and generate 320 random cells.
20 :w 16 :h w h * :n
args L { args 1 . I } { 42 } ? X
n { ; 2 D } M :g

# cnt(x, y): sum of the 8 neighbours (3x3 sum minus self).
{ :y :x 0 :c
  3 { :i 3 { :j y i 1 - + h + h % w * x j 1 - + w + w % + g \ . c + :c } T } T
  c
} :cnt

# step: next[g] = 1 iff neighbours==3 or (neighbours==2 and alive).
{ n { :k k w % k w / cnt g k . - :c c 3 = c 2 = g k . & | } M } :step

# show: render '#' (35) for alive, '.' (46) for dead, rows joined by '\n'.
{ h { :r w { :q g r w * q + . 35 46 ? } M B } M "\n" * } :show

# Headless mode: life.dm N SEED  -> run N generations, print grid once.
# Interactive mode: life.dm       -> animate (~80ms/frame); press q to quit.
args L
  { args 0 . I { ; step :g } T show V }
  { { 1 } { G show V step :g K "q" = { Q } {} ? 80 Z } W } ?
