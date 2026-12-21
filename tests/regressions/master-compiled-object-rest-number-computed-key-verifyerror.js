// oxpecker-expect[1.9.2]: equal
// Rhino master 4c3d79b, compiled mode: an object pattern with a rest element and a computed key
// whose value the optimizer types as a number (a number literal, arithmetic on literals, a
// number-typed local), inside a function:
//   interpreted: ok ("y")
//   compiled:    java.lang.VerifyError: Bad type on operand stack
// The parser keeps a computed key in a temporary `let` so it is evaluated once, and gives the
// rest operation the list of keys to leave out, the temporary's name among them
// (Parser.destructuringObject, Node.OBJECT_IDS_PROP). That list is a property of the node, not
// a child of it, so the optimizer's pass that inserts a conversion where a number-typed local
// meets an operand that must be an object never sees the read; BodyCodegen's OBJECT_REST case
// then generates it with generateExpression and stores the result with AASTORE, a primitive
// double into an Object[]. A string key, a key that is a call's result or an untyped variable,
// the same pattern without the rest element, and the same statement at the top level of a
// script (no typed locals there) all run the same in both modes. In a parameter list it is the
// same crash: function f({[1]: a, ...r}) {}. engine262 agrees with the interpreter.
// On 1.9.2 a computed key in a pattern is a SyntaxError in both modes.
// The same kind of miss as t262-compound-assign-element-verifyerror.js (`obj[p] &&= 2` with a
// number-typed `p`).
// Found by `oxpecker gen --run` on master, 2026-12-20, the day destructured parameters were
// first drawn: function ({[0o20000000000]: p3, ...p4}) {}.
// Replay: OXPECKER_RHINO=master oxpecker diff tests/regressions/master-compiled-object-rest-number-computed-key-verifyerror.js
function f(o) {
    var {[1]: a, ...r} = o;
    return Object.keys(r).join();
}
__probe("rest", f({1: 2, y: 3}));
