// Rhino 1.9.2 and master 4c3d79b: `padStart` with a target length of 2^53 crashes
// both modes with java.lang.StringIndexOutOfBoundsException ("String index out of range: -2",
// from AbstractStringBuilder.setLength), which the script cannot catch. The length is converted
// to an int that wraps negative. The spec asks for a RangeError here (the result would exceed
// the maximum string length); a small length works (`"m".padStart(5)` has length 5), and other
// large lengths wrap to other negative ints (`padStart(3221225471)`: index -1073741826).
//   interpreted: crash (StringIndexOutOfBoundsException)     compiled: crash (the same)
// Found by `oxpecker fuzz` on master (27-minute campaigns of 2026-12-04 and 2026-12-07, the
// first with a string as a method's receiver: primitive_method_call), shrunk by the loop to
// this one line.
// Replay: oxpecker diff tests/regressions/string-padstart-length-2-53-crashes-both-modes.js
("m").padStart(9.007199254740992e15);
