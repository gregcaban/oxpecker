// [symbol]
var v2 = Symbol.toStringTag;
// [bigint]
const big5 = 65536n;
// [while_loop]
var n7 = 0;
while ((() => {
    const n8 = 0;
    var b9 = n7 < n8;
    return b9;
})()) {
    const n11 = n7++;
}
__probe("step", n7, big5, v2);
// [object_reflection]
var o13 = { value: Symbol };
var o14 = { a: o13 };
try {
    var o16 = Object.defineProperties(v2, o14);
} catch (e17) {
    __probe("catch", e17, o14, o13, n7, big5, v2);
}
__probe("step", o14, o13, n7, big5, v2);
// [binary]
var v18 = true ?? o14;
__probe("step", v18, o14, o13, n7, big5, v2);
// [reassignment]
n7 = 4294967294;
__probe("step", v18, o14, o13, n7, big5, v2);
v2[3];
