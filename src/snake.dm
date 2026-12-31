# Classic Snake (24x16 board) in Domus.
# Interactive (no args): WASD or arrow keys to steer, q to quit.
# Headless (args: MOVES SEED): run the scripted moves string (wasd), then print board once (deterministic seed).
# Globals (all setup leaves the stack empty):
#   w = 24 board width, h = 16 board height, n = w*h = 384 cells (flat index y*w+x)
#   q = snake body list of flat cell indices, HEAD LAST (so q _1 . is the head)
#   f = food cell index, s = score (food eaten), d = current direction index 0..3
#   lv = alive flag (1 alive, 0 dead); nd = new direction index computed per tick
#   m = direction character consumed from the moves string (headless) or key read (interactive)
# d indexes "dsaw": 0='d' (D key, right +1), 1='s' (down +w), 2='a' (A key, left -1),
# 3='w' (W key, up -w). Standard WASD steering; string positions are lookup indices.
24 :w 16 :h w h * :n
# args L { args 1 . I } 42 ? X: seed RNG with args[1] if present, else 42.
# ? is a value branch, so its second operand `42` is a plain value (not a block),
# and X consumes it to seed the random generator. (Same idiom as src/life.dm.)
args L { args 1 . I } 42 ? X
# ( -- ) Build the initial snake: 3 cells in a horizontal row near centre.
# q starts as []; `3 { ... } T` iterates k = 0,1,2 and appends
# k + n//2 + w//2 - 2 to q with `q \ A ;` (the `\` inserts q under the computed
# index, A appends and leaves the updated list, `;` drops it).
[] :q 3 { n 2 / w 2 / + 2 - + q \ A ; } T
# ( -- ) Place food at a uniformly random free cell:
# `n D` picks random.randrange(n); `q f F )` finds its index in q (F = -1 if
# absent, ) adds 1 -> 0 for absent). W loops the `{ n D :f q f F ) }` body
# while its result is truthy, i.e. retries until the chosen cell is NOT in q.
{ n D :f q f F ) } {} W
# s = score 0, d = initial direction index 0 ('d' -> +1, right), lv = alive 1.
0 :s 0 :d 1 :lv
# One game tick: reads direction character from variable m (set by the headless
# loop or by K in interactive mode before calling t).
# t ( -- ): advance the snake one cell. Reads globals w, n, q, f, s, d, lv, m;
# writes globals d, q, f, s, lv. Uses local nd, hd, np, u.
{
  # nd = desired direction index. `"dsaw" m F` searches the string for m:
  # m='d'->0, 's'->1, 'a'->2, 'w'->3; an unrecognised char gives -1 (not found).
  # `m L !` is logical NOT of len(m): 1 for the empty string (no key pressed),
  # 0 otherwise. Subtracting it from the F result means:
  #   m=''    -> F=0 (empty string found at position 0), 0-1 = -1 => nd=-1
  #   m='d'   -> F=0, 0-0 = 0;  m='s' -> 1;  m='a' -> 2;  m='w' -> 3
  #   m='q'   -> F=-1, -1-0 = -1 (unrecognised -> nd=-1, same as "no move").
  # So no key pressed (or an unrecognised key) yields nd = -1 and is ignored
  # by the `nd 0 >=` guard below. :nd stores nd in t's local scope.
  "dsaw" m F m L ! - :nd
  # Accept nd only if nd >= 0 (a real direction) AND nd is not the opposite of
  # d. Opposites are two apart in "dsaw", so `(nd + 2) % 4 == d` (modulo 4)
  # detects a reversal; `!` negates that equality. The `nd 0 >=` guard is
  # needed: for nd=-1 the modulo test alone would accept it against most d
  # (e.g. d=0 gives (-1+2)%4 = 1 != 0). If both checks pass, store nd into
  # global d; else keep the old direction.
  nd 0 >= nd 2 + 4 % d = ! & { nd :d } {} ?
  # hd = current head cell index = last element of q (q is head-last).
  q _1 . :hd
  # np = proposed new head index. `[1 w _1 0 w -]` is the 4-element offset
  # table [1, w, -1, -w] (w=24): `d .` selects offset d (0..3) and `hd +` adds
  # it to head hd: d=0 ('d') -> +1 (right), d=1 ('s') -> +w (down one row),
  # d=2 ('a') -> -1 (left), d=3 ('w') -> -w (up one row).
  [1 w _1 0 w -] d . hd + :np
  # Collision / bounds test; the four clauses are ANDed (&) on the stack:
  #   1) `np n / !` : NOT(np // n). With Python floor division, negative np
  #      gives -1 or less (truthy -> ! = 0), 0 <= np < n gives 0 (falsy ->
  #      ! = 1), and np >= n gives >=1 (truthy -> ! = 0). So this is 1 iff
  #      0 <= np < n (inside the flat board, not off-board).
  #   2) `:u` stores u = np % w - hd % w, the horizontal movement in the
  #      current row (wrapping across a row edge gives a large |u|, e.g.
  #      23 - 0 = 23 when moving right off the right edge).
  #   3) `u u * 2 <` : u*u < 2, so u is -1, 0 or 1, i.e. NO horizontal
  #      wrap-around (a wrap has |u| >= 2, which must be rejected).
  #   4) `q np F ) !` : `q np F` finds np in q (index 0..len-1 if present,
  #      or -1 if absent); `)` adds 1 (absent -> 0, present at index 0 -> 1,
  #      present later -> >=2); `!` (logical NOT) turns 0 into 1 and any
  #      nonzero into 0. So this clause is 1 iff np is NOT in q, and 0 for
  #      EVERY occupied cell including q[0] (the tail).
  # If all clauses are true, the new head is legal -> growth/food branch;
  # otherwise -> death branch (0 :lv).
  np n / ! np w % hd w % - :u u u * 2 < & q np F ) ! &
  {
    # Legal move: q np A :q appends the new head (q is head-last).
    # If np == f, food was eaten: `s ) :s` increments the score, and
    # `{ n D :f q f F ) } {} W` picks a new random food cell not in q.
    # Else `q 1 _1 , :q` computes q[1:] (`,` is coll start len ,, and negative
    # len means slice to end), dropping tail q[0] so length stays constant.
    q np A :q
    np f = { s ) :s { n D :f q f F ) } {} W } { q 1 _1 , :q } ?
  } { 0 :lv } ?
} :t
# Render score + alive flag + 16x24 board (o body, @ head, * food, . empty):
# r ( -- s ): build a 400-code board buffer b (16 rows of 24 chars + '\n'), then return one string
# containing "score=<s> alive=<lv>\n" followed by the board with row breaks.
# Local p is a body cell index; b is a list of 400 character codes:
#   `'. 24 * '\n + 16 * B :b` : 24 copies of '.' + '\n' (25 chars), repeated
#     16 times into a 400-char string, then `B` on a string returns its list
#     of integer codes ([46, ..., 10, ...], length 400) into b.
#   `q { :p b p : w / + 111 P ; } T` : for each body cell index p in q, compute
#     `p + p // w` (`p` dup with `:`, push `w` with space after colon, `/`, `+`;
#     space after ':' means dup+index, NOT assignment `:w`!). Adding `p // w`
#     skips past the '\n' after every row. `P` sets b[idx] = 111 ('o') in place
#     and leaves b on the stack; `;` drops that reference.
#   `b q _1 . : w / + 64 P ;` : same for the head (q[-1]), writing 64 ('@').
#   `b f : w / + 42 P ;` : same for the food, writing 42 ('*').
#   `"score=" s S + " alive=" + lv S + "\n" + b B +` : `b B` converts the
#     400-code list back into a string (16 rows of 24 chars separated by '\n',
#     plus a trailing '\n'), and prepends the score/alive header.
{
  '. 24 * '\n + 16 * B :b
  q { :p b p : w / + 111 P ; } T
  b q _1 . : w / + 64 P ;
  b f : w / + 42 P ;
  "score=" s S + " alive=" + lv S + "\n" + b B +
} :r
# Entry dispatch on `args L` (argument count):
#   HEADLESS (args present): :mv = moves string args[0], :i = move index 0.
#     W loops while `lv i mv L < &` is true (alive AND i < len(mv)): each
#     iteration takes one char `mv i 1 ,` -> m, runs a tick t, then increments i.
#     `r V` prints the final board/score once when the loop ends.
#   INTERACTIVE (no args): `W` runs `{ lv }` as its condition block and the
#     body each frame: G clears the screen, `r V` renders, `120 Z` sleeps
#     120 ms, `K :m` reads a key into m, `"q" = { Q } {} ?` quits on q, then
#     `t` advances one tick. After death, `r V` prints the last board,
#     "GAME OVER\n" V prints the message, and Q exits with status 0.
args L
  { args 0 . :mv 0 :i { lv i mv L < & } { mv i 1 , :m t i ) :i } W r V }
  { { lv } { G r V 120 Z K :m m "q" = { Q } {} ? t } W r V "GAME OVER\n" V Q } ?
