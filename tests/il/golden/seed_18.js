// [builtin_object_instance]
var arr2 = new Array(8);
// [bigint]
var big3 = 10n;
// [builtin_object_instance]
var f4 = WeakMap;
const o5 = new f4();
// [typed_array]
let f6 = Float64Array;
const n7 = 37;
let o8 = new f6(n7);
__probe("step", o8, n7, f6, o5, f4, big3);
// [string_concat_chain]
var s10 = "";
for (let i11 = 0; i11 < 1; i11++) {
    var n13 = 1.5;
    s10 += n13;
}
const n14 = 1;
var s15 = s10 + n14;
__probe("step", n14, s10, o8, n7, f6, o5);
// [element_assignment]
arr2[1] = f6;
__probe("step", s15, n14, s10, o8, n7, f6);
function f16(p17, p18) {
    arr2[f6] = s15;
    var f19 = function () {
        return o5;
    };
    o8.toString = Array;
    const o20 = Math;
    let b23 = !arr2;
    let n24 = -1000.0;
    var n25 = o20.min(p18, arr2);
    !n25;
    !n24;
    !b23;
    return 1000.0;
}
for (let i29 = 0; i29 < 10; i29++) {
    var n31 = f16(n7, f16);
}
__probe("warm", f16, s15, n14, s10, o8, n7);
// [super_property_update]
[big3, f6, f16];
var o34 = {
    __proto__: o8,
    m() {
        super.y <<= n14;
    },
};
let v36 = o34["m"]();
__probe("step", v36, o34, f16, s15, n14, s10);
// [switch]
switch (f16) {
    default:
        break;
}
__probe("step", v36, o34, f16, s15, n14, s10);
f16(8, v36);
