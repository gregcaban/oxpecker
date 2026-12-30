// [builtin_object_instance]
var f1 = Array;
var arr2 = new f1(8);
let f4 = WeakMap;
var o5 = new f4();
__probe("step", o5, f4, arr2, f1);
// [trivial_function]
var f7 = function () {
    return 8;
};
__probe("step", f7, o5, f4, arr2, f1);
// [binary]
let v8 = 8 || arr2;
__probe("step", v8, f7, o5, f4, arr2, f1);
// [reassignment]
var n9 = f4 ^ f7;
f7 = f4;
__probe("step", n9, v8, f7, o5, f4, arr2);
// [array]
var arr10 = [f4, 10n];
// [builtin_object_instance]
var arr11 = [arr10];
const f13 = Array;
var arr14 = new f13(2);
// [for_of_pattern_loop]
for (let [i15 = arr10, {prototype: i16, 1: i17 = v8, 0: i18 = o5} = arr14, i19] of arr11) {
    const o21 = /\u017F{2,}/u;
}
__probe("step", arr14, f13, arr11, arr10, n9, v8);
// [array]
let arr22 = [f13, arr14, 8, v8, 8];
__probe("step", arr22, arr14, f13, arr11, arr10, n9);
// [string]
var s23 = "-0";
__probe("step", s23, arr22, arr14, f13, arr11, arr10);
function f24(p25, p26) {
    const arr27 = new f1();
    return p26;
}
for (let i28 = 0; i28 < 10; i28++) {
    f24(arr10, arr10);
}
__probe("warm", f24, s23, arr22, arr14, f13, arr11);
// [property_update]
arr22.length &= 2;
__probe("step", f24, s23, arr22, arr14, f13, arr11);
// [computed_property_update]
arr14[undefined] |= 8;
__probe("step", f24, s23, arr22, arr14, f13, arr11);
// [reassignment]
f7 = n9;
__probe("step", f24, s23, arr22, arr14, f13, arr11);
// [super_property_update]
var o33 = {
    __proto__: arr2,
    m() {
        super.__proto__ ??= 0b110111101;
    },
};
var s34 = "m";
o33[s34]();
__probe("step", s34, o33, f24, s23, arr22, arr14);
const arr36 = f24(arr14, arr10);
__probe("changed", arr36, s34, o33, f24, s23, arr22);
