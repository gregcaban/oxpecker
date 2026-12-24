// [float]
let n0 = 0.5;
// [undefined]
let v1 = undefined;
// [binary]
const n2 = v1 ** n0;
__probe("step", n2, v1, n0);
var n3 = n0 ^ n0;
__probe("step", n3, n2, v1, n0);
// [regexp_tree]
const o4 = /\u{1F600}(?:(?!..\u017F\\|\w\P{Z}\.|\SZ))\t/gu;
__probe("step", o4, n3, n2, v1, n0);
function f5(p6) {
    for (var i7 in o4) {
        break;
    }
    let s10 = "󻲌BÑgBÛ";
    return n3;
}
function f11(p12, {valueOf: p13, then: p14 = n0, ...p15} = o4) {
    o4.valueOf = f5;
    return n0;
}
for (let i16 = 0; i16 < 100; i16++) {
    f5(n0);
}
for (let i19 = 0; i19 < 10; i19++) {
    const s21 = "1";
    let n22 = f11(s21, o4);
}
__probe("warm", f11, f5, o4, n3, n2, v1);
var n24 = f11("\"");
f5("\"");
__probe("end", n24, f11, f5, o4, n3, n2);
