// Rhino 1.9.2 and master 4c3d79b, compiled mode: a generator that yields inside a block scope
// (a block declaring `let`, a `with`) after a try/catch statement in that block resumes in the
// function's own scope, the block's scope gone, and leaving the block then drops one scope too
// many. On 1.9.2 that is a crash the script cannot catch, ClassCastException "NativeCall cannot
// be cast to NativeWith"; on master, where the scope chain is not cast, it is silent: after the
// yield the block's `let` is not defined, and after the block the generator's own parameter is
// not (`p` below is a ReferenceError; an assignment to the `let` creates a global). The
// interpreter keeps both.
//   interpreted: "number" "number", then "number"
//   compiled:    crash (1.9.2) | "undefined" "number", then "undefined" (master)
// Cause, read in master's source: BodyCodegen saves the scope register across a yield only
// while its reference count is not zero (generateSaveLocals; the count is raised by each scope
// entered and lowered by each LEAVE_SCOPE the code generator visits), and on resumption the
// register otherwise holds the activation. IRFactory emits one CATCH_SCOPE and two LEAVE_SCOPE
// for a catch clause (one on the way out of the body, one for a catch condition that does not
// hold), and the code generator counts both: every try/catch lowers the count by one for the
// rest of the function. One scope deep that makes it zero. The count predicts the rest: two
// scopes deep with one try/catch agrees, with two it fails; a try/catch at function level
// before the block is enough; try/finally without a catch agrees.
// On 1.9.2 a block declaring only `const` agrees (it makes no scope object there).
// engine262 agrees with the interpreter.
// Found by `oxpecker fuzz` on master (60-minute campaign of 2026-12-08, generator_protocol, two
// signatures: a 35-line program whose `finally` read the generator's parameter); reduced by
// hand. An earlier form of this file called it master-only and tied it to an inner generator.
// Replay: oxpecker diff tests/regressions/compiled-generator-scope-lost-at-yield-after-try-catch.js
function* g(p) {
    {
        let o = 1;
        try { p; } catch (e) { }
        yield 5;
        __probe("in the block", typeof o, typeof p);
    }
    __probe("after the block", typeof p);
}
var it = g(1);
__probe("first", it.next().value);
__probe("second", it.next().done);
