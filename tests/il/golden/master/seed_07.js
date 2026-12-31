// [array]
var arr2 = [1000000000.0];
let arr3 = [arr2, arr2];
__probe("step", arr3, arr2);
// [element_assignment]
arr3[7] = arr2;
__probe("step", arr3, arr2);
// [function_call]
const n6 = Number(false);
__probe("step", n6, arr3, arr2);
// [computed_property_retrieval]
var arr7 = arr3[arr2];
__probe("step", arr7, n6, arr3, arr2);
function f8(p9, p10, p11, p12) {
    256 >>> n6;
    return 256;
}
function f14(p15, p16) {
    var n17 = 0b1111111111111111;
    return arr7;
}
for (let i19 = 0; i19 < 10; i19++) {
    var n21 = f8(256, f14, f14, i19);
}
for (let i22 = 0; i22 < 10; i22++) {
    const arr24 = f14(arr7, i22);
}
__probe("warm", f14, f8, arr7, n6, arr3, arr2);
const arr25 = f14(arr3, arr7);
let n26 = f8(256, Number, false, arr25);
__probe("end", n26, arr25, f14, f8, arr7, n6);
