// [null]
var v0 = null;
// [string]
const s1 = "\ud800";
// [bigint]
var big2 = 8500n;
// [string]
var s3 = "";
// [api_function_call]
var n5 = parseFloat(s1);
__probe("step", n5, s3, big2, s1, v0);
// [direct_call_arity]
function f6(p7, p8) {
    var b10 = p7 === undefined;
    return b10 ? -1 : p7;
}
var arr14 = [];
var arr15 = arr14;
function f18() {
    let v19 = f6(10, 0);
    return v19;
}
const v20 = f18();
const n21 = arr15.push(v20);
const n22 = 1e-15;
const v23 = f6(n22);
const n24 = arr15.push(v23);
var v25 = f6(10, 0, arr14);
var n26 = arr15.push(v25);
let v27 = f6();
arr15.push(v27);
__probe("step", v27, n26, v25, n24, v23, n22);
// [array_spread]
let arr29 = [...arr14, 0, n26];
var arr30 = arr29;
__probe("step", arr30, arr29, v27, n26, v25, n24);
