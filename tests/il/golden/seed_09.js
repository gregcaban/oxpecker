// [array]
const arr0 = [];
// [symbol]
let s2 = "\\";
// [builtin_function]
Symbol.for(s2);
const f4 = parseInt;
// [builtin_object_instance]
var o6 = new WeakSet();
// [string]
const s7 = "";
// [number_computation]
const n9 = 2;
const s10 = s2 && s2;
var n11 = Math.sqrt(s10);
Math.sqrt(s2);
__probe("step", n11, s10, n9, s7, o6, f4);
// [trivial_function]
var f13 = function () {
    return n11;
};
__probe("step", f13, n11, s10, n9, s7, o6);
// [computed_property_update]
o6[0xbfffffff] %= 0xbfffffff;
__probe("step", f13, n11, s10, n9, s7, o6);
function f15(p16, p17, p18, p19 = Math) {
    var n21 = 0;
    return 0xbfffffff;
}
for (let i22 = 0; i22 < 10; i22++) {
    var n24 = 4;
    const b25 = i22 == n24;
    if (b25) {
        arr0.length = 100;
    }
    f15(arr0, f4, s10, o6);
}
__probe("end", f15, f13, n11, s10, n9, s7);
