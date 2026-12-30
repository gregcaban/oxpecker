// oxpecker-expect[master]: equal
// Rhino 1.9.2: a number spread into an array literal, which is a TypeError by the spec (a
// number is not iterable; engine262, and master a2b607f3c5 in every mode), is no error in either
// mode, and the two disagree. The interpreter spreads the members of the java.lang.Number the
// value is wrapped in (nine functions: the array has length 11 with the two empty slots);
// compiled code spreads nothing (length 2). Without the empty slots it is the same, 9 against 0.
// The array-literal form of interpreted-object-spread-of-number-copies-java-members.js.
//   interpreted: [<hole>, nine Java methods, <hole>]     compiled: [<hole>, <hole>]     spec: TypeError
// Found by `oxpecker fuzz` on 1.9.2 (hour-long campaign census-long-2026-12-29-192, 2026-12-29), shrunk by
// `oxpecker shrink` from five lines to three.
// Replay: oxpecker diff tests/regressions/array-literal-spread-of-number-copies-java-members.js
var arr12 = [, ...0o35223, ,];
var arr13 = arr12;
__probe("step", arr13);
