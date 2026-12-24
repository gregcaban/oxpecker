// [array]
let arr0 = [];
// [symbol]
const s2 = "\\";
// [builtin_object_instance]
Symbol.for(s2);
const f5 = WeakSet;
var o6 = new f5();
// [string]
const s7 = "";
// [number_computation]
const o8 = Math;
var n9 = 2;
var n11 = o8.sqrt(s2 && s2);
o8.sqrt(s2);
__probe("step", n9, o8, s7, o6, f5, s2);
// [trivial_function]
var f13 = function () {
    return n11;
};
__probe("step", f13, n11, n9, o8, s7, o6);
// [computed_property_update]
o6[0xbfffffff] %= 0xbfffffff;
__probe("step", f13, n11, n9, o8, s7, o6);
function f15(p16, p17, p18, p19 = o8) {
    var n20 = 0;
    var n21 = n20;
    return 0xbfffffff;
}
for (let i22 = 0; i22 < 10; i22++) {
    if (i22 == 4) {
        var n27 = 6052;
    }
    f15(arr0, f5, s2);
}
__probe("end", f15, f13, n11, n9, o8, s7);
