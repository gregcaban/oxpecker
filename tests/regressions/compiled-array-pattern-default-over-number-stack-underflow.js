// Rhino 1.9.2 and master a2b607f3c5, compiled mode: a function that declares names with an array
// pattern holding a default value, from a source the optimizer types as a number, does not
// compile: Codegen throws java.lang.IllegalStateException "Stack underflow: -1" for the whole
// script, so compiled code crashes before running a line, whether the function is ever called
// or not. The interpreters run the script (the function is not called here; called, the
// pattern throws the TypeError a number that is not iterable deserves).
//   interpreted: ok     compiled: crash (IllegalStateException: Stack underflow: -1)
// What it depends on, by variants: the pattern in a function (the same line at the top level
// runs), a default on any element (`[a, b] = 8` compiles), a source that is a number literal or
// a local variable holding one (a parameter, a string and an array literal compile); `var`,
// `let` and `const` alike, the default first or second, one element or two. engine262 agrees
// with the interpreter (oxpecker judge: compiled-wrong). The same exception as
// compiled-relop-arg-stack-underflow.js, by another road.
// Found by `oxpecker fuzz` on 1.9.2 (hour-long campaign census-long-2026-12-29-192, 2026-12-29), 132 lines,
// shrunk by `oxpecker shrink` to these three. The names the pattern reads are not declared:
// nothing runs.
// Replay: oxpecker diff tests/regressions/compiled-array-pattern-default-over-number-stack-underflow.js
function f88(p89, p90) {
    let [v93 = o29, v94] = 0o10;
}
