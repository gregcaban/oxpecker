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
// [string_match]
let n12 = ("aa").search(o9);
__probe("step", n12, o9, arr8, v2);
// [for_in_loop]
for (const i13 in arr8) {
}
__probe("step", n12, o9, arr8, v2);
