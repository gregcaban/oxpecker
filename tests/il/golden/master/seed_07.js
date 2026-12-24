// [float]
var n0 = 1000000000.0;
// [integer]
var n1 = 256;
// [array]
var arr2 = [n0];
let arr3 = [arr2, arr2];
// [string]
var s5 = "è\\å\u001e򯬟";
__probe("step", s5, arr3, arr2, n1, n0);
// [type_test]
var s6 = typeof n1;
const s7 = "symbol";
let b8 = s6 === s7;
__probe("step", b8, s7, s6, s5, arr3, arr2);
// [prototype_overwrite]
const f9 = Object;
const o10 = new f9();
var o12 = Object.setPrototypeOf(arr2, o10);
__probe("step", o12, o10, f9, b8, s7, s6);
// [integer]
const n13 = 0o1363;
__probe("step", n13, o12, o10, f9, b8, s7);
// [builtin_object_instance]
const f14 = WeakSet;
new f14();
__probe("step", f14, n13, o12, o10, f9, b8);
// [negative_zero]
let n17 = 1;
n17 = ~n17;
var n20 = -0;
let f21 = Object;
let n22 = 0;
const n23 = n17 * n22;
var b25 = f21.is(n23, n20);
var f26 = function (p27) {
    var n28 = 7;
    let n29 = n28;
    const n30 = n29 * p27;
    n29 = n30;
    const f31 = Object;
    const n33 = n29 * 0;
    const b36 = f31.is(n33, -0);
    return b36;
};
let n37 = 1;
var b40 = f26(-n37);
__probe("step", b40, n37, f26, b25, n23, n22);
// [java_echo_arith]
var n43 = 127 / 256;
let o44 = J;
const s46 = o44.typeOf(n43);
__probe("step", s46, o44, n43, b40, n37, f26);
// [string_text]
var s48 = ("1e3").concat(b8);
let s49 = s48;
__probe("step", s49, s48, s46, o44, n43, b40);
function f50(p51, p52, p53, p54) {
    var n55 = n37 | s6;
    var b56 = s7 instanceof p52;
    const b58 = b8 > s6;
    let n59 = 0o12;
    return n37;
}
function f60(p61, p62, p63, ...p64) {
    const v65 = o44.echo(arr2);
    [3, -8, 3, -1];
    return "1e3";
}
for (let i67 = 0; i67 < 10; i67++) {
    f50(s48, f26, 256, n37);
}
for (let i70 = 0; i70 < 10; i70++) {
    f60(Number, s5, n20, f21, f60);
}
__probe("warm", f60, f50, s49, s48, s46, o44);
let s73 = f60(o44, s7, n37, f9, f14);
f50(s48, f14, 1, n22);
__probe("end", s73, f60, f50, s49, s48, s46);
