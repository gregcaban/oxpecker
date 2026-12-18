// Rhino 1.9.2 and master 4c3d79b, interpreted mode: `return()` on a generator suspended inside
// a `try` whose `finally` yields throws `TypeError: Yield from closing generator`. The spec
// runs the `finally`, and its `yield` suspends the generator again: `return()` answers
// `{ value: 1, done: false }`, which is what compiled code gives. The interpreter keeps the
// rule of the old `close()` of JavaScript 1.7 generators, where a closing generator may not
// yield.
//   interpreted: "catch", TypeError     compiled: "step", { value: 1, done: false }
// Found by `oxpecker fuzz` on master (60-minute campaign of 2026-12-08, generator_protocol
// driving a generator object by hand); three of its signatures were this, one of them through
// a `catch` that yields before the `finally` does.
// Replay: oxpecker diff tests/regressions/interpreted-generator-return-yield-in-finally-throws.js
function* g(p) {
    try {
        yield p;
    } finally {
        yield p;
    }
}
var o = g(1);
o.next();
try {
    __probe("step", o.return());
} catch (e) {
    __probe("catch", e);
}
