// oxpecker-expect[master]: java-types
// oxpecker-expect: equal
// Rhino master a2b607f3c5, and d98cf9da4e before it (the target was called master-next until
// 2026-12-29, which is this file's name), the second interpreter (InterpreterV2) alone: an
// integer literal reaches a Java host function as java.lang.Double, where the original
// interpreter and compiled code both pass java.lang.Integer. JavaScript sees no difference; a
// Java embedder that casts an argument or a result to Integer does.
//   interpreted     javaTypes: String | Integer
//   compiled        javaTypes: String | Integer
//   interpreted-v2  javaTypes: String | Double
// Directly as an argument (`__probe("p", 1)`) it is the same. A property that Rhino computes as
// an int (`"ab".length`) is an Integer in all three. The cause is not read in Rhino's source.
// Because nearly every generated program passes an integer to a probe, this is most of what the
// second interpreter differs in: at d98cf9da4e, of the first 300 generated programs (seeds 1 to
// 300, 2026-12-22) it stood alone on a Java type in 10 and all three modes differed in Java
// types in 68, and it stood alone on no hard verdict.
// On 1.9.2 there is no second interpreter and the two modes agree.
// Found by `oxpecker gen -n 300 --seed 1 --run` at d98cf9da4e, 2026-12-22 (case 282, 45 lines),
// shrunk by `oxpecker shrink` to these two lines.
// Replay: oxpecker run tests/regressions/master-next-interpreted-v2-integer-literal-is-a-double.js
var n4 = 1;
__probe("step", n4);
