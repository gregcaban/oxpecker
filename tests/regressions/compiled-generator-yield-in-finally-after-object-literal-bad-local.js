// Rhino 1.9.2 and master a2b607f3c5, compiled mode: a generator with a `yield` in the `finally`
// of a `try` whose body holds an object literal does not compile: Codegen throws
// java.lang.IllegalStateException "bad local variable type: 0 at index: 9" for the whole script,
// so compiled code crashes before running a line (the generator below is never called). The
// interpreters run the script.
//   interpreted: ok     compiled: crash (IllegalStateException: bad local variable type)
// By hand-written variants: `function* (p) { try { var x = {a: 1}; } finally { yield 5; } }`
// crashes the same way on both targets, and with `var x = 1` in the `try` it compiles. The same
// exception as t262-yield-in-forof-catch-verifyerror.js and
// compiled-generator-let-in-conditional-block-before-yield.js; seen once before with a method in
// the literal and a catch (docs/findings-explained.md section 7) and left without a file then. Not judged by
// engine262 (the program names the Java object J; nothing in it runs).
// Found by `oxpecker fuzz` on master (hour-long campaign lines-long-2026-12-31b, 2026-12-31), shrunk by
// `oxpecker shrink`.
// Replay: oxpecker diff tests/regressions/compiled-generator-yield-in-finally-after-object-literal-bad-local.js
var f23 = function* (p24) {
    try {
        var b31 = o28.defineProperty(J, "a", { get: f1 });
    } finally {
        yield parseInt;
    }
};
