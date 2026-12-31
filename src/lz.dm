# LZ77 lossless compression (c) and decompression (d) in Domus.
args ["-""-"] + :a a 1 . H :s s L :n [] :o 0 :i
a 0 . "c" = {
  { i n < } {
    n i - 4 >= { s s i 4 , i 4050 - 0 J == } { _1 } ? :q
    q 0 >= q i < & {
      n i - 19 E :m 4 :l
      { l m < { s q l + . s i l + . = } { 0 } ? } { l ) :l } W
      i q - 16 * l 4 - + 256 + :c
      o 0 A c 256 / A c 256 % A ; i l + :i
    } {
      s i . O :b o b A b 0 = { o 0 A ; } {} ? i ) :i
    } ?
  } W
} {
  { i n < } {
    s i . O :b i ) :i
    b { o b A ; } {
      s i . O :h i ) :i
      h { s i . O :t i ) :i h 256 * t + 256 - :c c 16 / :d c 16 % 4 + { ; o o o L d - . A ; } T } { o 0 A ; } ?
    } ?
  } W
} ?
a 2 . o B @
