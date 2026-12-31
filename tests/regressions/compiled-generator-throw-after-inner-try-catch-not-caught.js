// Rhino 1.9.2 and master a2b607f3c5, compiled mode: in a generator, an exception thrown inside a
// `try` after an inner try/catch statement of that `try` has completed is not caught by the
// outer `catch`: it leaves the generator. Below, the outer `try` holds an inner try/catch (whose
// body throws a ReferenceError that the inner catch takes) and then `yield v10`, v10 not
// declared: the ReferenceError belongs to the outer catch, which probes the parameter. Compiled
// code does not run that catch; `next()` throws the ReferenceError to the caller.
//   interpreted: the outer catch runs (probe "catch", the function)
//   compiled:    the caller's catch runs (probe "catch", the ReferenceError)
// What it depends on, by hand-written variants on both targets (runs/scratch/gen18):
//   function* f(p) { try { try { p; } catch (e) { } throw 2; } catch (e2) { } }  f(7).next();
// throws 2 out of compiled code. The inner statement needs a `catch` (try/finally is caught) and
// need not throw; the outer throw may be a `throw`, a call that throws or a failed lookup, with
// or without a `yield` before it; the inner try/catch before the outer `try`, not inside it, is
// caught; a plain function is caught. engine262 agrees with the interpreter (oxpecker judge:
// compiled-wrong). Rhino's source was not read; docs/findings-explained.md 5.4 has a neighbour
// (the scope register's count, which every try/catch lowers) that may be the same cause.
// Found by `oxpecker fuzz` on master (hour-long campaign lines-long-2026-12-31b, 2026-12-31), shrunk by
// `oxpecker shrink` (the names it left undeclared are part of the program).
// Replay: oxpecker diff tests/regressions/compiled-generator-throw-after-inner-try-catch-not-caught.js
var f7 = function* (p8) {
    try {
        try {
            var v20 = o16.source;
        } catch (e21) {
        }
        yield v10;
    } catch (e25) {
        __probe("catch", p8);
    } finally {
    }
};
var o27 = f7(f7);
try {
    var v36 = o27["next"](0);
} catch (e37) {
    __probe("catch", e37);
}
