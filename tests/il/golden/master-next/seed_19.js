// [boolean]
var b2 = true;
let b3 = true;
__probe("step", b3, b2);
// [number_computation]
null || null;
var n8 = 256;
n8 + Math;
const n10 = +Math;
var n11 = Math.max(Math, n8);
__probe("step", n11, n10, n8, b3, b2);
// [binary]
var n12 = n11 - b3;
__probe("step", n12, n11, n10, n8, b3, b2);
// [number_computation]
Math[6];
let n17 = 7;
var n19 = b2 * +Math;
var n20 = +n19;
Math.pow(Math, 2147483647);
var n23 = Math.trunc(Math.floor(2147483647));
-n20;
__probe("step", n23, n20, n19, n17, n12, n11);
let o25 = Math;
var n27 = +n11;
let n28 = o25.sqrt(n19);
const n29 = o25.sqrt(4294967294);
let n30 = n27 >> 4294967294;
const n31 = ~n19;
const n32 = o25.trunc(n19);
__probe("step", n32, n31, n30, n29, n28, n27);
