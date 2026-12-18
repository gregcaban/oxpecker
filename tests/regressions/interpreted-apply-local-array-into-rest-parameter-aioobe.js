// Rhino 1.9.2 and master 4c3d79b, interpreted mode: a function with three parameters and a rest
// parameter that calls itself through `apply` with an array held in a local crashes the
// interpreter with a raw Java exception at the inner call:
//   java.lang.ArrayIndexOutOfBoundsException: Index 9 out of bounds for length 9
//     at org.mozilla.javascript.CallFrame.initializeArgs
//     at org.mozilla.javascript.Interpreter.initFrame
// Compiled code makes the call (the probe shows 2). With the array literal written in the
// call, `f.apply(null, [a, r, 1, r])`, the interpreter is right too: it is the array read from
// a local that goes wrong. The same code as the `apply` into a rest parameter of
// t262-apply-rest-array-like-wrong.js.
//   interpreted: crash     compiled: "step", 2
// Found by `oxpecker fuzz` on master (60-minute campaign of 2026-12-08), there as a runaway
// recursion that compiled code ends with a stack overflow; one call is enough.
// Replay: oxpecker diff tests/regressions/interpreted-apply-local-array-into-rest-parameter-aioobe.js
var d = 0;
var f = function (a, b, c, ...r) {
    let arr = [a, r, 1, r];
    if (d++ < 1) f.apply(null, arr);
};
f(1, 2, 3, 4, 5);
__probe("step", d);
