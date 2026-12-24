// [array]
var arr2 = [1000000000.0];
const arr3 = [arr2, arr2];
// [builtin_function]
let f4 = Number;
__probe("step", f4, arr3, arr2);
// [type_test]
let s6 = typeof 256;
const s7 = "symbol";
var b8 = s6 === s7;
__probe("step", b8, s7, s6, f4, arr3, arr2);
// [prototype_overwrite]
var o10 = new Object();
Object.setPrototypeOf(arr2, o10);
__probe("step", o10, b8, s7, s6, f4, arr3);
// [integer]
const n13 = 0o1363;
__probe("step", n13, o10, b8, s7, s6, f4);
// [builtin_object_instance]
var f14 = WeakSet;
var o15 = new f14();
__probe("step", o15, f14, n13, o10, b8, s7);
// [negative_zero]
const n16 = 1;
let n17 = n16;
const n18 = ~n17;
n17 = n18;
let n19 = 0;
var n20 = -n19;
var n23 = n17 * 0;
var b24 = Object.is(n23, n20);
var b25 = b24;
var f26 = function (p27) {
    let n29 = 7;
    const n30 = n29 * p27;
    n29 = n30;
    var n33 = n29 * 0;
    const n34 = 0;
    const b36 = Object.is(n33, -n34);
    return b36;
};
var n37 = 1;
var n38 = -n37;
var b39 = f26(n38);
var b40 = b39;
__probe("step", b40, b39, n38, n37, f26, b25);
// [java_echo_arith]
var n43 = 127 / 256;
let o44 = J;
const s46 = o44.typeOf(n43);
__probe("step", s46, o44, n43, b40, b39, n38);
// [string_text]
let s47 = "1e3";
var s48 = s47.concat(b8);
let s49 = s48;
__probe("step", s49, s48, s47, s46, o44, n43);
function f50(p51, p52, p53, p54) {
    var n55 = n37 | s6;
    var f56 = String;
    return s48;
}
function f57(p58 = n17, ...p59) {
    let o60 = /^a/s;
    var o63 = {
        __proto__: arr3,
        m() {
            super.hasOwnProperty();
        },
    };
    var s64 = "m";
    o63[s64]();
    return f26;
}
for (let i67 = 0; i67 < 100; i67++) {
    let s69 = f50("è\\å\u001e򯬟", f50, 127, n19);
}
for (let i70 = 0; i70 < 100; i70++) {
    var f72 = f57(n18, n18, n16, 0);
}
__probe("warm", f57, f50, s49, s48, s47, s46);
var f73 = f57();
let s74 = f50(s47, f4, 0, n17);
__probe("end", s74, f73, f57, f50, s49, s48);
