// [reassignment]
var v2 = null;
v2 = null;
__probe("step", v2);
// [compare_with_if_else]
if (undefined === 0b10111111111111111111111111111111) {
    v2 << 0b10111111111111111111111111111111;
} else {
}
__probe("step", v2);
// [int_array]
let arr8 = [65536, -3, 0, 4294967295, -10, -10, 65536, 5];
__probe("step", arr8, v2);
// [regexp_tree]
let o9 = /a/g;
// [regexp_properties]
var f11 = function (p12) {
    __probe("step", p12, f11, o9, arr8, v2);
    return null;
};
o9.exec = f11;
try {
    var s14 = "-";
    let s16 = ("a").replace(o9, s14);
} catch (e17) {
    __probe("catch", e17, f11, o9, arr8, v2);
}
__probe("step", f11, o9, arr8, v2);
// [method_call]
var b18 = arr8.some();
__probe("step", b18, f11, o9, arr8, v2);
