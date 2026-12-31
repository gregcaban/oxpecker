// oxpecker-expect[master]: equal
// Rhino master a2b607f3c5: the modes agree; the file stays for 1.9.2.
// Rhino 1.9.2, compiled mode: an object-literal method that refers to `super` AFTER a try/catch
// statement whose catch clause declares a `let` crashes at the super reference with
// java.lang.ClassCastException "NativeWith cannot be cast to NativeCall", which the script
// cannot catch; the interpreter runs it. Below the catch clause runs (b18 is not declared), then
// `super[s21]` is evaluated outside it.
//   interpreted: ok     compiled: crash (ClassCastException)
// The exception of compiled-super-in-catch-clause-classcast.js, where `super` is inside the
// clause; here it is after it, so a scope of the clause is still the innermost one when the
// compiled super lookup takes the innermost scope for the method's activation. By hand-written
// variants on 1.9.2: with an empty catch body the modes agree, with `let x = e` in it the crash.
// engine262 agrees with the interpreter (oxpecker judge: compiled-wrong).
// Found by `oxpecker fuzz` on 1.9.2 (hour-long campaign lines-long-2026-12-31b-192, 2026-12-31), shrunk by
// `oxpecker shrink` (the names it left undeclared are part of the program).
// Replay: oxpecker diff tests/regressions/compiled-super-after-catch-clause-with-let-classcast.js
var o36 = {
    m() {
        try {
            let v30 = b18.stringify(n27);
        } catch (e31) {
            let v32 = e31.name;
        }
        const v35 = super[s21];
    },
};
var s37 = "m";
const v38 = o36[s37]();
