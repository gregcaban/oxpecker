// [float]
const n0 = 0.5;
// [undefined]
var v1 = undefined;
// [binary]
const n2 = v1 ** n0;
__probe("step", n2, v1, n0);
// [regexp_tree]
n0 ^ n0;
let o4 = /\u{1F600}(?:(?!..\u017F\\|\w\P{Z}\.|\SZ))\t/gu;
__probe("step", o4, n2, v1, n0);
function f5(p6) {
    const o8 = Math;
    let n9 = 255;
    var n11 = o8 >> o8;
    o8.trunc(o8);
    v1 + o8;
    var n14 = n9 >>> v1;
    return o8;
}
function f15(p16, {valueOf: p17, then: p18 = n0, ...p19} = o4) {
    Object.defineProperty(o4, "dotAll", { configurable: true, enumerable: true, get: f5, set: f5 });
    return p18;
}
for (let i20 = 0; i20 < 100; i20++) {
    f5(i20);
}
for (let i23 = 0; i23 < 10; i23++) {
    const s25 = "";
    var v26 = f15(s25);
}
__probe("warm", f15, f5, o4, n2, v1, n0);
f15("\\");
let o29 = f5(v1);
__probe("end", o29, f15, f5, o4, n2, v1);
