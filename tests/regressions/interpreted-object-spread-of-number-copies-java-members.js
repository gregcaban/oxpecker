// Rhino 1.9.2 and master 4c3d79b, interpreted mode: spreading a number into an object literal
// copies the members of the Java object behind it. `Object.keys({ ...127 })` is
// ["getClass", "wait", "readResolve", "hashCode", "notifyAll", "equals", "toString", "class",
// "notify"] in the interpreter and [] in compiled code; [] is what the spec gives (a number has
// no own enumerable properties), and what `Object.assign({}, 127)` gives in both modes. A
// string spreads correctly in both ({0: "a", 1: "b"}), a boolean gives [] in both: it is the
// number that reaches the spread as a java.lang.Integer and is wrapped as a Java object.
// engine262 agrees with the compiled mode.
//   interpreted: keys of java.lang.Integer     compiled: no keys
// Found by `oxpecker fuzz` on master (27-minute campaign of 2026-12-07, the first with a
// generator of object literals with a spread: object_spread), shrunk by the loop to
// `var o6 = { ...2147483646 };` and a probe.
// Replay: oxpecker diff tests/regressions/interpreted-object-spread-of-number-copies-java-members.js
var o = { ...127 };
__probe("keys", Object.keys(o));
