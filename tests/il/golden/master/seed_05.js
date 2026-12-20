// [undefined]
const v1 = undefined;
// [reassignment]
var v2 = null;
v2 = null;
__probe("step", v2, v1);
// [numeric_local_type_flip]
function f5(p6, p7) {
    var n8 = 255;
    var n9 = n8;
    let n11 = 2147483647;
    const n13 = n11 < n9 ? n11 : n9;
    n9 = n13;
    return [n9, n11];
}
var arr16 = [];
let n18 = 3;
try {
    const arr19 = f5(0, n18);
    var n20 = arr16.push(arr19);
} catch (e21) {
    let v22 = e21.name;
    arr16.push(v22);
}
try {
    const arr26 = f5(1000000000000.0, 0.0);
    arr16.push(arr26);
} catch (e28) {
    const n30 = arr16.push(e28.name);
}
const n31 = 1000;
try {
    const arr32 = f5(v1, n31);
    arr16.push(arr32);
} catch (e34) {
    let n36 = arr16.push(e34.name);
}
__probe("step", n31, n18, arr16, f5, v2, v1);
// [computed_property_update]
arr16[null] ??= 0b10111111111111111111111111111111;
__probe("step", n31, n18, arr16, f5, v2, v1);
// [chained_reassignments]
(3221225472n)["toLocaleString"]();
v2 = arr16;
__probe("step", n31, n18, arr16, f5, v2, v1);
