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
// [negative_zero]
const n17 = 7;
let n18 = n17;
const n20 = -0;
var n23 = n18 * 0;
const b25 = Object.is(n23, n20);
var f26 = function (p27) {
    const n28 = 0;
    let n29 = n28;
    const n30 = n29 * p27;
    n29 = n30;
    const f31 = Object;
    var n32 = 0;
    const n33 = n29 * n32;
    return f31.is(n33, -0);
};
var n37 = 1;
var n38 = -n37;
const b40 = f26(n38);
__probe("step", b40, n38, n37, f26, b25, n23);
n38 / n20;
