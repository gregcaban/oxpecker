// oxpecker-expect[master]: equal
// Rhino 1.9.2, both modes: an array literal with empty slots and spread elements crashes with
// java.lang.ArrayIndexOutOfBoundsException ("Index 0 out of bounds for length 0"), which the
// script cannot catch. The last spread is of undefined, which is a TypeError by the spec
// (engine262; oxpecker judge: all-wrong) and on master a2b607f3c5 in every mode. Two empty
// slots, three spreads of an empty string and a last empty slot crash the same way with no
// TypeError due; one empty slot before one spread of an empty string, and empty slots around a
// spread of an array, are right.
//   interpreted: crash (ArrayIndexOutOfBoundsException)     compiled: crash (ArrayIndexOutOfBoundsException)
// Found by `oxpecker fuzz` on 1.9.2 (hour-long campaign census-long-2026-12-29-192, 2026-12-29), shrunk by
// `oxpecker shrink` from four lines to two.
// Replay: oxpecker diff tests/regressions/array-literal-holes-and-empty-spreads-aioobe-both-modes.js
var o3 = new Object();
var arr7 = [, , ..."", ..."", ..."", ...o3[0], ,];
