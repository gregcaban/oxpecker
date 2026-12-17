// oxpecker-expect[1.9.2]: equal
// Rhino master 4c3d79b, both modes: `JavaMapIterator`, the prototype of the iterators over
// Java maps, is a global, and it is iterable but an iterator over no map: iterating it (a
// spread, `new Map(JavaMapIterator)`, a direct `JavaMapIterator.next()`) is a
// java.lang.NullPointerException ('Cannot invoke "java.util.Iterator.hasNext()" because
// "this.iterator" is null') that the script cannot catch. The same confusion as the string
// iterator prototype (t262-string-iterator-prototype-confusion-npe.js) and the array iterator
// prototype (master-typed-array-from-array-iterator-prototype-npe-both-modes.js). On 1.9.2
// the name is not defined, a ReferenceError in both modes.
//   both modes: crash (NullPointerException)
// Found by `oxpecker fuzz` on master (27-minute campaign of 2026-12-07:
// `new Map(JavaMapIterator, n, n)`).
// Replay: OXPECKER_RHINO=master oxpecker diff tests/regressions/master-java-map-iterator-prototype-npe-both-modes.js
var a = [...JavaMapIterator];
