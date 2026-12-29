// oxpecker-expect[master]: java-types
// oxpecker-expect[1.9.2]: equal
// Rhino master a2b607f3c5 (2026-12-29): fixed upstream; what is left is a difference of Java types (interpreted-v2 alone: trace[0] arg1 Integer vs Double).
// Rhino master 4c3d79b, compiled mode: a function that exits by an exception leaves the
// context's strictness as its own, for the rest of the top-level call. After a strict function
// has thrown, sloppy code behaves as strict where Rhino asks the context at run time: a write to
// a frozen object throws TypeError, a function created afterwards has no `arity`. After a sloppy
// function has thrown into a strict caller it is the other way round: a write to a frozen
// object in strict code is silently ignored. The interpreter restores the strictness on every
// exit, and on 1.9.2 both modes agree.
//   interpreted: "sloppy: ignored" 1, "strict: threw" TypeError
//   compiled:    "sloppy: threw" TypeError, "strict: ignored" 1
// Cause, read in master's source: BodyCodegen's prologue calls
// ScriptRuntime.enterFunctionStrictness(cx, isStrict), which sets Context.isStrictMode and
// returns the caller's, and the epilogue calls exitFunctionStrictness with it on the normal
// return only. The catch-all handler of a function with an activation calls
// exitActivationFunction and rethrows; a function with its variables in registers has no
// handler. The interpreter does it in a finally (InterpreterV2) and in exitFrame.
// engine262 agrees with the interpreter.
// Found by `oxpecker fuzz` on master (27-minute campaign of 2026-12-07, one signature: the
// `arity` of a method probed after a strict function had thrown, 0 against null); reduced by
// hand to the writes, which are what a program would notice.
// Replay: OXPECKER_RHINO=master oxpecker diff tests/regressions/master-compiled-strictness-not-restored-after-throw.js
function strictThrows() {
    "use strict";
    throw 1;
}
function sloppyThrows() {
    throw 1;
}
function strictCaller() {
    "use strict";
    try { sloppyThrows(); } catch (e) { }
    var o = Object.freeze({ a: 1 });
    try {
        o.a = 2;
        __probe("strict: ignored", o.a);
    } catch (e) {
        __probe("strict: threw", e);
    }
}
try { strictThrows(); } catch (e) { }
var o = Object.freeze({ a: 1 });
try {
    o.a = 2;
    __probe("sloppy: ignored", o.a);
} catch (e) {
    __probe("sloppy: threw", e);
}
strictCaller();
