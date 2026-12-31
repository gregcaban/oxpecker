// oxpecker-expect[master]: equal
// Rhino master a2b607f3c5 (2026-12-29): fixed upstream, the three modes agree; the file stays for the Rhino named below.
// Rhino 1.9.2 and master 4c3d79b, compiled mode: an object-literal method that refers to
// `super` inside a `catch` clause crashes at the super reference with
// java.lang.ClassCastException ("NativeWith cannot be cast to NativeCall" on 1.9.2,
// "CatchScope cannot be cast to NativeCall" on master), which the script cannot catch; the
// interpreter runs it. A read is enough. The same mechanism as
// compiled-super-in-block-with-lexical-declaration-classcast.js and
// compiled-super-in-with-or-for-let-classcast.js, with a third kind of scope: the compiled
// super lookup takes the innermost scope, here the catch clause's, for the method's activation.
//   interpreted: "function"     compiled: crash (ClassCastException)
// Found by `oxpecker fuzz` on master (27-minute campaign of 2026-12-04: `super[e] = 10n` in a
// catch clause, a ClassCastException naming LocalScope), shrunk by `oxpecker shrink`, reduced
// by hand.
// Replay: oxpecker diff tests/regressions/compiled-super-in-catch-clause-classcast.js
var o = {
    m() {
        try {
            throw 1;
        } catch (e) {
            return typeof super.toString;
        }
    },
};
__probe("catch", o.m());
