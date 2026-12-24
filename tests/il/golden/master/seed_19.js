// [null]
var v0 = null;
// [bigint]
var big1 = 375n;
__probe("step", big1, v0);
// [binary]
var v6 = v0 || v0;
__probe("step", v6, big1, v0);
// [number_computation]
const n8 = 256;
let v9 = n8 + Math;
+Math;
const n11 = Math.max(Math, n8);
__probe("step", n11, v9, n8, v6, big1, v0);
// [integer]
n11 - true;
const n13 = 2;
__probe("step", n13, n11, v9, n8, v6, big1);
// [regexp_tree]
Math[6];
let o15 = /a/iu;
// [string_split]
var s16 = " a";
const arr18 = s16.split(o15);
__probe("step", arr18, s16, o15, n13, n11, v9);
// [element_assignment]
Math[-2] = true;
__probe("step", arr18, s16, o15, n13, n11, v9);
