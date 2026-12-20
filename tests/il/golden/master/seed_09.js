// [array]
var arr0 = [];
// [symbol]
const f1 = Symbol;
const s2 = "\\";
var v3 = f1.for(s2);
// [builtin_object_instance]
var o6 = new WeakSet();
// [number_computation]
var o8 = Math;
const n9 = 2;
var s10 = s2 && s2;
var n11 = o8.sqrt(s10);
var n12 = o8.sqrt(s2);
__probe("step", n12, n11, s10, n9, o8, o6);
// [trivial_function]
var f13 = function () {
    return n11;
};
__probe("step", f13, n12, n11, s10, n9, o8);
// [computed_property_update]
o6[0xbfffffff] %= 0xbfffffff;
__probe("step", f13, n12, n11, s10, n9, o8);
function f15(p16, p17, p18, p19) {
    var n21 = 0;
    return 0;
}
for (let i22 = 0; i22 < 10; i22++) {
    let n24 = 5;
    let b27 = (i22 % n24) == 0;
    if (b27) {
        let v29 = arr0[n11];
        v29[8] <<= i22;
        const n31 = 24;
        new Uint16Array(n31);
    }
    let n33 = f15(arr0, f15, s10, arr0);
}
__probe("end", f15, f13, n12, n11, s10, n9);
