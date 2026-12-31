// Rhino 1.9.2 and master a2b607f3c5, every mode: a write to an element of a java.util.List at
// index 2147483647 crashes with java.lang.IndexOutOfBoundsException ("Index 2147483647 out of
// bounds for length 3"), which the script cannot catch. A write a little past the end
// (`l[100] = 1`) grows the list and a read far past the end gives undefined; at 2147483646 the
// write is a java.lang.OutOfMemoryError ("Requested array size exceeds VM limit"), the list
// being grown to the index first. Same family as the other Java exceptions that escape both
// modes (docs/findings-explained.md 5.5).
//   interpreted: crash (IndexOutOfBoundsException)     compiled: crash (IndexOutOfBoundsException)
// Found by `oxpecker fuzz` on 1.9.2 (hour-long campaign census-long-2026-12-29-192, 2026-12-29), shrunk by
// `oxpecker shrink` from seven lines to five.
// Replay: oxpecker diff tests/regressions/java-list-write-at-int-max-index-crashes-both-modes.js
const o7 = J;
let o8 = o7.list();
var v9 = o8;
let n10 = o7.size(v9);
o8[2147483647] = n10;
