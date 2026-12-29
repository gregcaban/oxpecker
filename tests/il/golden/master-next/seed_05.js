// [reassignment]
var v2 = null;
v2 = null;
__probe("step", v2);
// [compare_with_if_else]
const b4 = undefined === 0b10111111111111111111111111111111;
if (b4) {
    let n6 = v2 << 0b10111111111111111111111111111111;
} else {
}
__probe("step", b4, v2);
// [int_array]
var arr8 = [65536, -3, 0, 4294967295, -10, -10, 65536, 5];
__probe("step", arr8, b4, v2);
// [regexp_tree]
var o9 = /a/g;
// [builtin_function]
let f11 = Map;
// [string_replace]
let s13 = ("aa").replace(o9, f11);
__probe("step", s13, f11, o9, arr8, b4, v2);
// [element_update]
o9[-2] |= 0b10111111111111111111111111111111;
__probe("step", s13, f11, o9, arr8, b4, v2);
// [number_computation]
const o14 = Math;
var n15 = 9007199254740991;
var n16 = 2.0;
n16 + null;
+0b10111111111111111111111111111111;
let n19 = o14.imul(0b10111111111111111111111111111111, s13);
var n20 = n15 || n19;
const n21 = o14.trunc(s13);
let n22 = +n20;
const n23 = -n20;
__probe("step", n23, n22, n21, n20, n19, n16);
n15 ?? n22;
