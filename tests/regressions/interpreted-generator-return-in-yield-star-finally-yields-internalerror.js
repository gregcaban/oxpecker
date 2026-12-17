// Rhino 1.9.2 and master 4c3d79b, interpreted mode: `return()` on a generator suspended in a
// `yield*` inside a `try` whose `finally` yields ends the script with
// InternalError "Invalid JavaScript value of type org.mozilla.javascript.EcmaError", which the
// `try`/`catch` around the call does not catch. The spec closes the delegate, runs the
// `finally`, and its `yield` suspends the generator again: `return()` answers
// `{ value: 3, done: false }`, which is what compiled code gives. A second form of
// interpreted-generator-return-yield-in-finally-throws.js: there, without the `yield*`, the
// interpreter's "Yield from closing generator" is a TypeError a script can catch; here the
// Java EcmaError itself is handed on as if it were a JavaScript value. The delegate can be a
// generator or an array; with a `finally` that does not yield, or with no `try`, the modes agree.
//   interpreted: throws InternalError, no probe     compiled: "return", { value: 3, done: false }
// engine262 agrees with compiled code.
// Found by `oxpecker fuzz` on master (27-minute campaigns of 2026-12-04 and 2026-12-07 and the
// 60-minute one of 2026-12-08, generator_protocol; three signatures); reduced by hand.
// Replay: oxpecker diff tests/regressions/interpreted-generator-return-in-yield-star-finally-yields-internalerror.js
function* g() {
    try {
        yield* [1, 2];
    } finally {
        yield 3;
    }
}
var it = g();
it.next();
try {
    __probe("return", it.return(7));
} catch (e) {
    __probe("catch", e);
}
