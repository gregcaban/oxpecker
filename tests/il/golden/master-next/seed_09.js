// [array]
const arr0 = [];
// [symbol]
var f1 = Symbol;
// [builtin_object_instance]
f1.for("\\");
var o6 = new WeakSet();
// [string]
const s7 = "";
// [number_computation]
var s10 = "\\" && "\\";
var n11 = Math.sqrt(s10);
Math.sqrt("\\");
__probe("step", s10, s7, o6, f1, arr0);
// [trivial_function]
var f13 = function () {
    return n11;
};
__probe("step", f13, n11, s10, s7, o6, f1);
// [integer]
var n14 = 0xbfffffff;
__probe("step", n14, f13, n11, s10, s7, o6);
// [computed_property_update]
o6[n14] %= n14;
__probe("step", n14, f13, n11, s10, s7, o6);
function f15(p16, p17, p18, p19 = Math) {
    let n20 = 0;
    var n21 = n20;
    return n14;
}
for (let i22 = 0; i22 < 10; i22++) {
    let b25 = i22 == 4;
    if (b25) {
        arr0[8] <<= n14;
        let f27 = Uint16Array;
        const o29 = new f27(24);
    }
    f15(arr0, f1, s10, arr0);
}
__probe("end", f15, n14, f13, n11, s10, s7);
