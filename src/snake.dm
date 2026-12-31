# Classic Snake (24x16 board) in Domus.
# Interactive (no args): WASD or arrow keys to steer, q to quit.
# Headless (args: MOVES SEED): run the scripted moves string (wasd), then print board once (deterministic seed).
24 :w 16 :h w h * :n
args L { args 1 . I } 42 ? X
[] :q 3 { n 2 / w 2 / + 2 - + q \ A ; } T
{ n D :f q f F ) } {} W
0 :s 0 :d 1 :lv
# One game tick (consumes direction char from stack or variable m):
{
  "dsaw" m F m L ! - :nd
  nd 0 >= nd 2 + 4 % d = ! & { nd :d } {} ?
  q _1 . :hd
  [1 w _1 0 w -] d . hd + :np
  np n / ! np w % hd w % - :u u u * 2 < & q np F ) ! &
  {
    q np A :q
    np f = { s ) :s { n D :f q f F ) } {} W } { q 1 _1 , :q } ?
  } { 0 :lv } ?
} :t
# Render score + alive flag + 16x24 board (o body, @ head, * food, . empty):
{
  '. 24 * '\n + 16 * B :b
  q { :p b p : w / + 111 P ; } T
  b q _1 . : w / + 64 P ;
  b f : w / + 42 P ;
  "score=" s S + " alive=" + lv S + "\n" + b B +
} :r
args L
  { args 0 . :mv 0 :i { lv i mv L < & } { mv i 1 , :m t i ) :i } W r V }
  { { lv } { G r V 120 Z K :m m "q" = { Q } {} ? t } W r V "GAME OVER\n" V Q } ?
