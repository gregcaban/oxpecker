// [array]
const arr2 = [1000000000.0];
let arr3 = [arr2, arr2];
// [string]
let s5 = "è\\å\u001e򯬟";
__probe("step", s5, arr3, arr2);
// [unary]
const b6 = !256;
__probe("step", b6, s5, arr3, arr2);
// [integer]
var n7 = 0x9a47;
__probe("step", n7, b6, s5, arr3, arr2);
// [computed_method_call]
var v9 = arr2["flat"](n7);
__probe("step", v9, n7, b6, s5, arr3, arr2);
// [primitive_method_call]
var s10 = s5.bold();
__probe("step", s10, v9, n7, b6, s5, arr3);
function f11(p12, p13, p14, p15) {
    p13 >>= 256;
    return arr3;
}
function f16(p17, p18, p19) {
    [128, 10, 2, 10, 0];
    const n21 = 0x177;
    var b22 = arr3 > arr2;
    var n23 = 0o12;
    return s10;
}
for (let i24 = 0; i24 < 100; i24++) {
    const arr26 = f11(s5, s10, f11, 256);
}
for (let i27 = 0; i27 < 100; i27++) {
    f16(f11, 1000000000.0, 1000000000.0);
}
__probe("warm", f16, f11, s10, v9, n7, b6);
const s30 = f16(Number, 256, v9);
let arr31 = f11(s5, "flat", 1000000000.0, n7);
__probe("end", arr31, s30, f16, f11, s10, v9);
