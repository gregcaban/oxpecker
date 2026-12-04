// [array]
var arr2 = [1000000000.0];
var arr3 = [arr2, arr2];
// [builtin_function]
let f4 = Number;
__probe("step", f4, arr3, arr2);
// [prototype_overwrite]
!256;
let f7 = Object;
var o8 = new f7();
var o10 = Object.setPrototypeOf(arr2, o8);
__probe("step", o10, o8, f7, f4, arr3, arr2);
arr2.__proto__ = o8;
__probe("step", o10, o8, f7, f4, arr3, arr2);
// [builtin_object_instance]
var f11 = WeakSet;
let o12 = new f11();
__probe("step", o12, f11, o10, o8, f7, f4);
// [int32_boundary_arith]
var f13 = function (p14) {
    let n16 = 0o37777777777;
    var n18 = n16 + 1;
    let n19 = 0;
    var n20 = n18 | n19;
    n16 = n20;
    var n21 = 0;
    let n22 = n16 | n21;
    const n23 = 0;
    var n24 = n16 >>> n23;
    var n25 = 0;
    var n26 = n16 | n25;
    var b27 = n16 === n26;
    let arr28 = [n16, n22, n24, b27];
    return arr28;
};
var n30 = 0.5;
const s32 = "1";
let arr33 = f13(s32);
var arr34 = arr33;
__probe("step", arr34, arr33, s32, n30, f13, o12);
// [java_echo]
const o35 = J;
var v37 = o35.echo(2147483647);
__probe("step", v37, o35, arr34, arr33, s32, n30);
// [binary]
const n38 = f13 << Object;
__probe("step", n38, v37, o35, arr34, arr33, s32);
function f39(p40, p41, p42) {
    const o43 = Math;
    o43.max(n38, p42);
    p42 / n38;
    p42 && !p42;
    let s50 = ("è\\å\u001e򯬟").toUpperCase();
    let n51 = 0o12;
    return arr34;
}
function f52(p53, p54, p55, ...p56) {
    const b57 = "è\\å\u001e򯬟" > Object;
    b57 ? "è\\å\u001e򯬟" : Object;
    let v59 = f7.call(arr33, p53, p54, "è\\å\u001e򯬟");
    return 1000000000.0;
}
for (let i60 = 0; i60 < 100; i60++) {
    var arr62 = f39(n30, i60, arr3);
}
for (let i63 = 0; i63 < 100; i63++) {
    f52(n30, "è\\å\u001e򯬟", n38, f39);
}
__probe("warm", f52, f39, n38, v37, o35, arr34);
const n66 = f52(arr34, s32, n30, Object);
const arr67 = f39(2147483647, f13, arr3);
__probe("end", arr67, n66, f52, f39, n38, v37);
