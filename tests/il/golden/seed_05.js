// [null]
const v0 = null;
// [reassignment]
var v2 = v0;
v2 = v0;
__probe("step", v2, v0);
// [integer]
const n3 = 0b10111111111111111111111111111111;
__probe("step", n3, v2, v0);
// [compare_with_if_else]
const b4 = undefined === n3;
if (b4) {
    const n6 = v2 << n3;
} else {
}
__probe("step", b4, n3, v2, v0);
// [int_array]
var arr8 = [65536, -3, 0, 4294967295, -10, -10, 65536, 5];
__probe("step", arr8, b4, n3, v2, v0);
// [set_from_values]
var arr9 = [arr8, v0, arr8, v0, v2];
let f10 = Set;
var o11 = new f10(arr9);
var o12 = o11;
__probe("step", o12, o11, f10, arr9, arr8, b4);
// [date_from_string]
[o11, b4, b4];
const o16 = new Date("12/31/1999 23:59:59");
var o17 = o16;
var n18 = o17.getTime();
var n19 = n18;
__probe("step", n19, n18, o17, o16, o12, o11);
// [length_change]
o17.length = 1;
__probe("step", n19, n18, o17, o16, o12, o11);
