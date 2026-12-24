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
// [const_assignment]
var arr6 = [];
var arr7 = arr6;
var f8 = function (p9) {
    const n11 = 1000.5;
    var n13 = p9 + 1;
    var n14 = n13;
    n11++;
    return n11 + n14;
};
let n17 = 1000;
try {
    const n18 = f8(n17);
    const n19 = arr7.push(n18);
} catch (e20) {
    const v21 = e20.name;
    const n22 = arr7.push(v21);
}
const n23 = 1e-15;
try {
    var n24 = f8(n23);
    arr7.push(n24);
} catch (e26) {
    let v27 = e26.name;
    arr7.push(v27);
}
__probe("step", n23, n17, f8, arr7, arr6, n5);
// [array_spread]
let arr29 = [...arr6, n5, n17];
var arr30 = arr29;
__probe("step", arr30, arr29, n23, n17, f8, arr7);
