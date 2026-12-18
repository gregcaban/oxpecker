// oxpecker-expect[1.9.2]: equal
// Rhino master 4c3d79b, both modes: a typed array constructed from the array iterator
// prototype (Rhino exposes it as the global `ArrayIterator`) crashes with a raw Java exception:
//   java.lang.NullPointerException: Cannot invoke "org.mozilla.javascript.Scriptable.get(String,
//   org.mozilla.javascript.Scriptable)" because "obj" is null
//     at org.mozilla.javascript.ScriptableObject.getPropWalkingPrototypeChain
//     at org.mozilla.javascript.NativeArray.getLengthProperty
//     at org.mozilla.javascript.NativeArrayIterator.isDone
//     at org.mozilla.javascript.ES6Iterator.next
//     at org.mozilla.javascript.typedarrays.NativeTypedArrayView.js_constructor
// The prototype is iterable (it has Symbol.iterator and `next`) but is not an iterator over
// any array; `next` on it should be a TypeError. The same confusion as the string iterator
// prototype of t262-string-iterator-prototype-confusion-npe.js. On 1.9.2 the construction
// completes in both modes.
// Found by `oxpecker fuzz` on master (60-minute campaign of 2026-12-08).
// Replay: OXPECKER_RHINO=master oxpecker diff tests/regressions/master-typed-array-from-array-iterator-prototype-npe-both-modes.js
var o = new Int32Array(ArrayIterator);
