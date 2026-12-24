// [symbol]
var f0 = Symbol;
var v2 = f0("length");
// [array]
const arr3 = [];
// [integer]
let n4 = 9007199254740991;
// [builtin_object_instance]
let o6 = new Date();
// [integer]
var n7 = 934;
__probe("step", n7, o6, n4, arr3, v2, f0);
// [unary]
let n8 = n7;
n8--;
__probe("step", n8, n7, o6, n4, arr3, v2);
// [special_number]
const n10 = Infinity;
__probe("step", n10, n8, n7, o6, n4, arr3);
// [regexp_constructor]
var o12 = /a/g;
let s13 = "";
var o14 = new RegExp(o12, s13);
__probe("step", o14, s13, o12, n10, n8, n7);
function f15(p16, p17, p18, p19 = Date) {
    n4 + p16;
    var n21 = o14 >> o14;
    let v22 = new.target;
    return Date;
}
for (let i23 = 0; i23 < 100; i23++) {
    f15(arr3, f0, arr3, n4);
}
__probe("warm", f15, o14, s13, o12, n10, n8);
// [unary]
var n26 = n8++;
__probe("step", n26, f15, o14, s13, o12, n10);
// [number_computation]
let o27 = Math;
let n28 = 1024;
var n30 = o27.abs(n28);
o27.max(n7, n28);
__probe("step", n30, n28, o27, n26, f15, o14);
// [element_assignment]
arr3[4] = n7;
__probe("step", n30, n28, o27, n26, f15, o14);
// [length_change]
var n32 = 100;
arr3.length = n32;
__probe("step", n32, n30, n28, o27, n26, f15);
// [int32_coerce]
let n34 = n7 | 0;
__probe("step", n34, n32, n30, n28, o27, n26);
const f35 = f15(arr3, Date, arr3);
__probe("changed", f35, n34, n32, n30, n28, o27);
