// [float]
let n0 = 0.5;
// [undefined]
var v1 = undefined;
// [binary]
var n2 = v1 ** n0;
__probe("step", n2, v1, n0);
// [regexp_tree]
var n3 = n0 ^ n0;
let o4 = /\u{1F600}(?:(?!..\u017F\\|\w\P{Z}\.|\SZ))\t/gu;
__probe("step", o4, n3, n2, v1, n0);
function f5(p6) {
    arguments[1] = arguments;
    var v8 = arguments[1];
    const v9 = v8;
    n0 + v8;
    let n12 = 9007199254740992.0;
    const f14 = String.raw;
    var f15 = f14;
    var s16 = f15`
${arguments}length`;
    var s17 = s16;
    var f18 = function (p19) {
        var n20 = 0b1111111111111111111111111111111;
        let n21 = n20;
        n21 = n21 * n21;
        const n23 = 0;
        var n24 = n21 | n23;
        var n25 = 0;
        const arr30 = [n21, n24, n21 >>> n25, n21 === (n21 | 0)];
        return arr30;
    };
    let n31 = 1;
    let n32 = 0.5;
    let n33 = 2147483647;
    const s34 = "1";
    var arr36 = f18(n32);
    return n2;
}
function f37(p38 = o4, p39, p40) {
    var n42 = 1;
    const f43 = parseInt;
    let n44 = f43("Zz", n42);
    const n45 = n44;
    const {__proto__: {a: v46 = n44} = o4} = p38;
    var b47 = n3 == p39;
    let arr48 = [0, 7, -2, 8, -9, 8, 1073741824, 2147483646, 1073741823, -7];
    return v46;
}
for (let i49 = 0; i49 < 10; i49++) {
    let n51 = f5(f5);
}
for (let i52 = 0; i52 < 100; i52++) {
    var s54 = "÷Ò";
    let v55 = f37(o4, s54, n2);
}
__probe("warm", f37, f5, o4, n3, n2, v1);
const v57 = f37(o4, "\"", n0);
f5(v1);
__probe("end", v57, f37, f5, o4, n3, n2);
