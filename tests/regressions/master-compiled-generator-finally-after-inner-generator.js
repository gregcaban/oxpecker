// oxpecker-expect[1.9.2]: equal
// Rhino master 4c3d79b, compiled mode: a generator whose `try` body creates and runs an inner
// generator (itself with a try/catch/finally) between two yields fails on its third `next()`:
// compiled code throws ReferenceError ('"p" is not defined', its own parameter) where the
// interpreter runs the `finally` and probes. On 1.9.2 both modes run the `finally`.
//   interpreted: "step", then no exception     compiled: "catch", ReferenceError
// Not reduced further: shorter forms written by hand (no inner generator, an inner generator
// that is not run, an inner function that is not a generator) agree in both modes.
// Found by `oxpecker fuzz` on master (60-minute campaign of 2026-12-08, generator_protocol);
// shrunk by the loop and then by `oxpecker shrink`.
// Replay: OXPECKER_RHINO=master oxpecker diff tests/regressions/master-compiled-generator-finally-after-inner-generator.js
var g = function* (p) {
    try {
        var v = yield p;
        var h = function* (q) {
            try {
            } catch (e) {
            } finally {
            }
        };
        const o = h(h);
        try {
            const r = o["next"]("next");
        } catch (e) {
        }
        yield v;
    } finally {
        __probe("step", p);
    }
};
var it = g(g);
try {
    var a = it["next"]();
    var b = it["next"]();
    var c = it["next"]();
} catch (e) {
    __probe("catch", e);
}
