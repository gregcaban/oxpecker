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
// [callsite_relink]
var f6 = function (p7, p8) {
    return p7 / p8;
};
var arr10 = [];
var arr11 = arr10;
for (let i12 = 0; i12 < 3; i12++) {
    arr11.push(f6(s1, i12));
}
var n16 = 7;
var v17 = f6(f6, n16);
var n18 = arr11.push(v17);
let n20 = arr11.push(f6(s1, f6));
__probe("step", n20, n18, v17, n16, arr11, arr10);
// [compare]
const b21 = n18 > v17;
__probe("step", b21, n20, n18, v17, n16, arr11);
const b22 = s1 < f6;
__probe("step", b22, b21, n20, n18, v17, n16);
