// [array]
var arr2 = [1000000000.0];
let arr3 = [arr2, arr2];
// [builtin_function]
let f4 = Number;
// [string]
const s5 = "è\\å\u001e򯬟";
__probe("step", s5, f4, arr3, arr2);
// [type_test]
var s6 = typeof 256;
let s7 = "symbol";
var b8 = s6 === s7;
__probe("step", b8, s7, s6, s5, f4, arr3);
arr2.__proto__;
function f10(p11, p12, p13, p14) {
    const b15 = delete p14.c;
    const n16 = 256 >>> b8;
    return arr2;
}
function f17(p18, p19) {
    /.\*(?<g1>(?<![^\S\s]\\Ab|x\u2028Zx)_(?<=\uD83D\uDE00\d[^$\u0130]{0}?))(?=a[^\S\w]\\)/gm;
    const o21 = Math;
    const n24 = +1e+21;
    let n25 = n24 / 256;
    o21.floor(1e+21);
    +1073741823;
    var n28 = 0b0;
    delete p18[f4];
    return f10;
}
for (let i30 = 0; i30 < 10; i30++) {
    f10(1000000000.0, f10, 256, s5);
}
for (let i33 = 0; i33 < 100; i33++) {
    f17(arr2, s6);
}
__probe("warm", f17, f10, b8, s7, s6, s5);
let f36 = f17(arr2, 256);
f10(256, f4, f17, s7);
__probe("end", f36, f17, f10, b8, s7, s6);
