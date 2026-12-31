// [array]
const arr0 = [];
// [symbol]
const s2 = "\\";
const v3 = Symbol.for(s2);
// [builtin_function]
var f4 = parseInt;
// [builtin_object_instance]
var o6 = new WeakSet();
// [number_computation]
var n9 = 2;
const s10 = s2 && s2;
var n11 = Math.sqrt(s10);
Math.sqrt(s2);
__probe("step", s10, n9, o6, f4, v3, s2);
// [trivial_function]
var f13 = function () {
    return n11;
};
__probe("step", f13, n11, s10, n9, o6, f4);
// [integer]
var n14 = 0xbfffffff;
__probe("step", n14, f13, n11, s10, n9, o6);
// [computed_property_update]
o6[n14] %= n14;
__probe("step", n14, f13, n11, s10, n9, o6);
function f15(p16, p17, p18, p19 = Math) {
    var n21 = 0;
    return n14;
}
for (let i22 = 0; i22 < 10; i22++) {
    var n24 = 4;
    let b25 = i22 == n24;
    if (b25) {
        f4.call(arr0, s2);
    }
    f15(arr0, f13, s10, Math);
}
__probe("end", f15, n14, f13, n11, s10, n9);
