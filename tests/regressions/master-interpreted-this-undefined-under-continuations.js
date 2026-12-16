// oxpecker-expect[1.9.2]: equal
// Rhino master 4c3d79b, interpreted mode: in a script run through
// Context.executeScriptWithContinuations(script, scope) the top-level `this` is undefined, not
// the global object. The harness takes that entry point for interpreted code whenever the
// source names __pause or Continuation (the string below is enough), and runs compiled code
// through Script.exec(cx, scope, globalThis); on 1.9.2 both give the global object.
// Rhino's behaviour, not the harness's: harness-java/tools/ThisUnderContinuations.java shows it
// with Rhino's classes alone on a scope from initSafeStandardObjects() (the deprecated
// two-argument Script.exec(cx, scope) gives undefined on master as well, Context.evaluateString
// the global object), and tests/test_harness.py runs it. executeScriptWithContinuations has no
// parameter for `this`, so an embedder on master cannot give such a script its global object.
//   interpreted: `this` is undefined ("object" to typeof, 0 to arithmetic: 256 / this is Infinity)
//   compiled:    the global object
// Found by `oxpecker fuzz` on master (60-minute campaign of 2026-12-08): four signatures, each
// a program with `this` at top level and a continuation somewhere in its text.
// Replay: OXPECKER_RHINO=master oxpecker diff tests/regressions/master-interpreted-this-undefined-under-continuations.js
var s = "__pause";
__probe("step", this, typeof this);
