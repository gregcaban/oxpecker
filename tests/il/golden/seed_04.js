// [undefined]
var v1 = undefined;
// [binary]
const n2 = v1 ** 0.5;
__probe("step", n2, v1);
// [regexp_tree]
var n3 = 0.5 ^ 0.5;
var o4 = /\u{1F600}(?:(?!..\u017F\\|\w\P{Z}\.|\SZ))\t/gu;
__probe("step", o4, n3, n2, v1);
function f5(p6) {
    for (var i7 in o4) {
        break;
        var f9 = Proxy;
    }
    let s10 = "󻲌BÑgBÛ";
    return n3;
}
function f11(p12, {valueOf: p13, then: p14}) {
    var f15 = Object;
    const arr17 = f15.getOwnPropertySymbols(o4);
    0.5 << 0.5;
    const {length: {a: v19 = arr17} = o4} = arr17;
    let v20 = o4.dotAll;
    const arr21 = [];
    let arr22 = arr21;
    var f23 = function (p24) {
        var n25 = 1;
        const n26 = p24 * n25;
        const n27 = n26;
        var n30 = p24 + 1;
        var n31 = 1;
        var b32 = p24 < n31;
        if (b32) {
            let v34 = n27--;
        }
        return n27 + n30;
    };
    try {
        let n37 = f23(1000);
        arr22.push(n37);
    } catch (e39) {
        const n41 = arr22.push(e39.name);
    }
    var n42 = 2.2250738585072014e-308;
    try {
        const n43 = f23(n42);
        arr22.push(n43);
    } catch (e45) {
        const v46 = e45.name;
        const n47 = arr22.push(v46);
    }
    p14 = f5;
    f5 = f23;
    f23 = f5;
    f5 = p14;
    return o4;
}
for (let i48 = 0; i48 < 10; i48++) {
    f5(f11);
}
for (let i51 = 0; i51 < 10; i51++) {
    const o54 = f11("\u0000­2򠍧󸟸Ò", o4);
}
__probe("warm", f11, f5, o4, n3, n2, v1);
let o56 = f11(" ", o4);
var n57 = f5(f5);
__probe("end", n57, o56, f11, f5, o4, n3);
