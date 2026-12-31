# LZ77 lossless compression (c) and decompression (d) in Domus.
# Args setup: `args ["-""-"] + :a` appends two default "-" strings to the
# supplied argv. The program reads paths a[0] (mode: "c" or "d") and a[1]
# (input), a[2] (output); "-" means stdin/stdout. `a 1 . H :s` reads the
# input into a Latin-1 string s (one character per byte, 0..255), `s L :n`
# caches its length, `[] :o` is the empty output byte-list, `0 :i` is the
# cursor into s. Stack is empty after setup.
args ["-""-"] + :a a 1 . H :s s L :n [] :o 0 :i
# Mode test `a 0 . "c" =` leaves 1 for compress, 0 for anything else; `?` takes
# `(cond then else -- )` so the FIRST block below is `then` (compress) and the
# second is `else` (decompress). Both loops push `{ i n < }` then the body
# block before `W` (which runs cond, pops its boolean, runs body if truthy).
a 0 . "c" = {
  # COMPRESSOR LOOP. Locals: q = match position (-1 if none), m = max match
  # length, l = current match length, c = packed 16-bit token, b = literal byte.
  # Globals read: s, n, i; global written: o (via A), i.
  # Window condition: at least 4 bytes remain, since matches start at len 4.
  { i n < } {
    # Match search. If the tail has >= 4 bytes:
    #   `s s i 4 ,` : stack is s, s, i, 4; `,` pops 4 (count), i (start),
    #     then the second s (the string), and pushes s[i:i+4], i.e. the
    #     4-byte needle; the first s remains underneath for `==` below.
    #   `i 4050 - 0 J` : max(0, i-4050), the lower bound of the allowed
    #     search window (a 4050-byte look-back window). Written as a max with
    #     0 instead of a conditional: for i < 4050 this is 0, otherwise i-4050.
    #   `==` pops (start, needle, haystack) and calls str.find(needle, start),
    #     scanning FORWARD from the lower bound over the WHOLE string s (it is
    #     not limited to the prefix s[:i], but any hit at or after i would be
    #     a zero-distance match, which cannot pass the checks below).
    # The result q is the first index >= max(0, i-4050) where that 4-byte
    # sequence occurs, or -1 if none. If fewer than 4 bytes remain, q = -1.
    n i - 4 >= { s s i 4 , i 4050 - 0 J == } { _1 } ? :q
    # `q 0 >= q i < &` accepts the match only when a 4-byte needle was found
    # (q >= 0) and it starts strictly before the cursor (q < i).
    q 0 >= q i < & {
      # Extend the match from length 4 up to min(19, n-i) (the 4-bit length
      # field stores 0..15, so len-4 <= 15); m is the cap, l the current len.
      n i - 19 E :m 4 :l
      # While l < m and s[q+l] == s[i+l], increment l. The block leaves 1
      # (equality) or 0 (mismatch / at cap); `W` consumes it each iteration.
      { l m < { s q l + . s i l + . = } { 0 } ? } { l ) :l } W
      # Pack code = 16*(i-q) + (l-4) + 256. The +256 offset guarantees every
      # token has a nonzero high byte (0 would mean a literal). The window
      # bounds distance <= 4050 (< 4096 = 16^3) and len-4 <= 15, so the token
      # stays below 65536 and fits in two bytes.
      i q - 16 * l 4 - + 256 + :c
      # Emit [0, c//256, c%256]: the 0 marks a match, then the high and low
      # bytes of the token. `o 0 A c 256 / A c 256 % A` appends each in turn
      # (A leaves the updated list on the stack), `;` drops the final list.
      # `i l + :i` advances the cursor by the consumed match length.
      o 0 A c 256 / A c 256 % A ; i l + :i
    } {
      # No usable match -> emit a literal byte. `s i . O :b` reads s[i] as
      # its byte code b, then `o b A` appends b to global list o (pushing o).
      # `b 0 =` pushes the condition ON TOP OF that pushed o reference; `?`
      # consumes cond/then/else (leaving that earlier o reference beneath):
      #   - b == 0: runs `{ o 0 A ; }` (in current scope), appending a second
      #     0 to o so NUL encodes as [0, 0]. The inner `;` drops one of the
      #     two o references on the stack, leaving one o reference.
      #   - b != 0: runs `{}` (no-op), leaving the one o reference pushed
      #     earlier by `o b A`.
      # So EACH literal leaves one extra reference to the SAME o list on the
      # stack (match branch drops its A results with `;` and leaves 0 extra).
      # Nothing reads those extra references: `?` and `W` operate on the top
      # of the stack, and the final line reloads o by name. (Stack depth
      # simply grows by 1 per literal during compression.)
      # `i ) :i` advances the cursor by 1.
      s i . O :b o b A b 0 = { o 0 A ; } {} ? i ) :i
    } ?
  } W
} {
  # DECOMPRESSOR LOOP. Reads the byte stream s via cursor i, appends decoded
  # bytes to global o. Locals: b = current byte, h/t = token high/low bytes,
  # c = decoded token, d = match distance. T consumes `len` once at loop
  # start and pushes a fresh iteration index on the stack each pass.
  { i n < } {
    # Read one byte b = s[i] and advance i.
    s i . O :b i ) :i
    # If b != 0: literal byte, append it (`o b A ;`).
    # If b == 0: marker; read the next byte h = s[i] and advance i.
    b { o b A ; } {
      s i . O :h i ) :i
      # h truthy (nonzero high byte) -> this is a 3-byte match token:
      #   read t = s[i] (low byte) and advance i;
      #   c = 256*h + t - 256, undoing the +256 packing offset;
      #   d = c // 16 is the match distance; len = c % 16 + 4.
      # `len { ; o o o L d - . A ; } T` (`len` = c % 16 + 4 is pushed right
      # before the block) pushes len for T; T pops len once and runs the body
      # len times. Each iteration starts with only T's index on the stack:
      #   `;` drops that loop index -> stack empty.
      #   `o o o` pushes three references to o -> [o, o, o].
      #   `L d -` pops the top o, computes len(o) - d (source index) ->
      #     [o, o, len(o)-d].
      #   `.` pops index and second o -> reads byte o[len(o)-d] (because we
      #     append and read the growing o, distances d < len copy repeated
      #     patterns, i.e. overlapping RLE) -> [o, byte].
      #   `A` appends byte to the first o and pushes o -> [o].
      #   `;` drops that reference -> stack empty for T's next index.
      # h == 0 -> a NUL literal marker: the following byte is 0, so append
      # one 0 byte with `o 0 A ;`.
      h { s i . O :t i ) :i h 256 * t + 256 - :c c 16 / :d c 16 % 4 + { ; o o o L d - . A ; } T } { o 0 A ; } ?
    } ?
  } W
} ?
# Write the output: `o B` converts the list of byte codes into a Latin-1
# string, and `@` writes it to path a[2] (or stdout when it is "-").
a 2 . o B @
