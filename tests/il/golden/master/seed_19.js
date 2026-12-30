// [null]
let v0 = null;
// [bigint]
const big1 = 375n;
// [boolean]
var b2 = true;
let b3 = true;
// [builtin_function]
var f5 = isNaN;
__probe("step", f5, b3, b2, big1, v0);
// [number_computation]
var v6 = v0 || v0;
const v9 = 256 + Math;
+Math;
var n11 = Math.max(Math, 256);
__probe("step", v9, v6, f5, b3, b2, big1);
// [binary]
const n12 = n11 - b3;
__probe("step", n12, n11, v9, v6, f5, b3);
// [integer]
var n13 = 2;
__probe("step", n13, n12, n11, v9, v6, f5);
// [element_update]
Math[6] &= n13;
__probe("step", n13, n12, n11, v9, v6, f5);
// [computed_property_retrieval]
const v14 = Math[v6];
__probe("step", v14, n13, n12, n11, v9, v6);
// [callback_property]
Math.toString = f5;
__probe("step", v14, n13, n12, n11, v9, v6);
