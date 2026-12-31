// [symbol]
var v2 = Symbol.toStringTag;
// [bigint]
const big5 = 65536n;
// [activation_pair]
var f6 = function (p7, p8) {
    var n10 = 3;
    const n11 = 256;
    let n12 = n11;
    const n13 = p7 % p7;
    n10 = n13;
    return n10 + n12;
};
var f15 = function (p16, p17) {
    const n20 = arguments.length;
    var n22 = 3;
    var n23 = 256;
    let n24 = n23;
    n22 = p16 % p16;
    return n22 + n24;
};
const n28 = f6(3, 3);
const n29 = f15(3, 3);
var arr30 = [n28, n29];
const arr31 = arr30;
__probe("step", arr31, arr30, n29, n28, f15, f6);
// [unbound_function_call]
const f32 = Symbol.bind(v2);
__probe("step", f32, arr31, arr30, n29, n28, f15);
// [reassignment]
f15 = f6;
__probe("step", f32, arr31, arr30, n29, n28, f15);
// [bigint]
const big33 = 4294967296n;
__probe("step", big33, f32, arr31, arr30, n29, n28);
// [element_retrieval]
let v34 = v2[3];
__probe("step", v34, big33, f32, arr31, arr30, n29);
