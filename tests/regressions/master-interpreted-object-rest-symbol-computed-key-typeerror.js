// oxpecker-expect[master]: java-types
// oxpecker-expect[1.9.2]: equal
// Rhino master a2b607f3c5 (2026-12-29): fixed upstream; what is left is a difference of Java types (trace[0] arg1 Double vs Integer).
// Rhino master 4c3d79b, interpreted mode: an object pattern with a rest element and a computed
// key whose value is a Symbol throws
//   interpreted: TypeError: The object is not a string
//   compiled:    ok ("rest" | 2 | "y" | 0)
// Without the rest element both modes read the Symbol-keyed property. The rest operation gets
// the keys to leave out; the interpreter's instruction turns each computed one into a string
// first (Interpreter.DoObjectRest: ScriptRuntime.toString(computedKey)), which a Symbol refuses,
// where compiled code hands the key over as it is and ScriptRuntime.doObjectRest, which both
// call, has a case for a Symbol. engine262 agrees with compiled code (oxpecker judge:
// interpreted-wrong). On 1.9.2 a computed key in a pattern is a SyntaxError in both modes.
// Found by `oxpecker fuzz` on master (27-minute campaign of 2026-12-21, the first with computed
// keys drawn in patterns: `let {[v4]: v7, ...o8} = arr0` with v4 = Symbol.for("a")), reduced by
// hand from the 58-line program recorded.
// Replay: OXPECKER_RHINO=master oxpecker diff tests/regressions/master-interpreted-object-rest-symbol-computed-key-typeerror.js
var s = Symbol.for("a");
var src = {y: 1};
src[s] = 2;
let {[s]: v, ...o} = src;
__probe("rest", v, Object.keys(o).join(), Object.getOwnPropertySymbols(o).length);
