// [null]
var v0 = null;
// [string]
const s4 = "😀";
__probe("step", s4, v0);
// [number_computation]
v0 || v0;
const o7 = Math;
var n8 = 256;
const v9 = n8 + o7;
var n10 = +o7;
var n11 = o7.max(o7, n8);
__probe("step", v9, n8, o7, s4, v0);
// [typed_array_from]
n11 - true;
o7[6];
const n16 = 16;
const o17 = new ArrayBuffer(n16);
const o18 = o17;
let n19 = 0;
var n20 = 1;
var o22 = new Int32Array(o18, n19, n20);
const o23 = o22;
const v25 = o23.byteLength;
var v26 = o23.buffer;
const v27 = v26;
__probe("step", v27, v26, v25, o23, o22, n20);
o7 % n10;
