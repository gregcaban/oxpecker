// [undefined]
const v1 = undefined;
// [reassignment]
var v2 = null;
v2 = null;
__probe("step", v2, v1);
// [int32_boundary_arith]
var f5 = function (p6) {
    let n8 = 0o0;
    n8 = n8 * p6;
    let n10 = 0;
    const n11 = n8 | n10;
    var n13 = n8 >>> 0;
    const n14 = 0;
    var n15 = n8 | n14;
    return [n8, n11, n13, n8 === n15];
};
var n18 = 1;
let n19 = 0.5;
var arr22 = f5("1");
var v23 = arr22;
__probe("step", v23, arr22, n19, n18, f5, v2);
// [chained_reassignments]
arr22 ^ v23;
f5 = v23;
v23 = v2;
__probe("step", v23, arr22, n19, n18, f5, v2);
// [computed_property_update]
arr22[null] ??= 0b10111111111111111111111111111111;
__probe("step", v23, arr22, n19, n18, f5, v2);
// [primitive_method_call]
const s26 = "toLocaleString";
(3221225472n)[s26]();
__probe("step", s26, v23, arr22, n19, n18, f5);
