// [undefined]
const v1 = undefined;
var n2 = v1 ** 0.5;
__probe("step", v1);
// [binary]
let n3 = 0.5 ^ 0.5;
__probe("step", n3, n2, v1);
// [regexp_tree]
let o4 = /\u{1F600}(?:(?!..\u017F\\|\w\P{Z}\.|\SZ))\t/gu;
__probe("step", o4, n3, n2, v1);
function f5(p6) {
    for (var i7 in o4) {
        const n9 = 0x1fffffffffffff;
        var o12 = {
            __proto__: o4,
            m() {
                var v11 = super.toString(n2, o4);
            },
        };
        const s13 = "m";
        o12[s13]();
    }
    let f15 = Boolean;
    o4.valueOf = f15;
    --p6;
    return f15;
}
function f17(p18, ...p19) {
    const o20 = globalThis;
    return 0.5;
}
for (let i21 = 0; i21 < 10; i21++) {
    let f23 = f5(v1);
}
for (let i24 = 0; i24 < 100; i24++) {
    var arr26 = [f5];
    var n27 = f17(arr26, arr26, arr26, arr26);
}
__probe("warm", f17, f5, o4, n3, n2, v1);
f17([f5, v1]);
var f30 = f5(0.5);
__probe("end", f30, f17, f5, o4, n3, n2);
