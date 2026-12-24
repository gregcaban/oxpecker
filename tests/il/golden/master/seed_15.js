// [integer]
var n0 = 4294967294;
// [symbol]
const f1 = Symbol;
// [boolean]
f1.toStringTag;
var b3 = true;
// [while_loop]
const n6 = 0;
var n7 = n6;
while ((() => {
    let n8 = 0;
    return n7 < n8;
})()) {
    let n11 = n7++;
}
__probe("step", n7, n6, b3, f1, n0);
// [number_text]
let s12 = "0x";
var n13 = 0;
try {
    var s15 = n6.toString(n13);
} catch (e16) {
    __probe("catch", e16, n13, s12, n7, n6, b3);
}
__probe("step", n13, s12, n7, n6, b3, f1);
// [int32_boundary_arith]
var f17 = function (p18) {
    const n19 = 0b10000000000000000;
    var n20 = n19;
    n20 = n20 + p18;
    const n22 = 0;
    var n23 = n20 | n22;
    var n25 = n20 >>> 0;
    const b28 = n20 === (n20 | 0);
    return [n20, n23, n25, b28];
};
const n30 = 1;
const n31 = 0.5;
var n32 = 2147483647;
const s33 = "1";
var arr34 = f17(n32);
const arr35 = arr34;
__probe("step", arr35, arr34, s33, n32, n31, n30);
arr34 / n13;
