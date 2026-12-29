// [symbol]
const f1 = Symbol;
var s2 = "'";
f1(s2);
const s5 = "1";
Symbol.for(s5);
let f7 = Symbol;
// [integer]
f7.hasInstance;
var n10 = 0b11111111111111111111111111111111;
__probe("step", n10, f7, s5, s2, f1);
// [number_computation]
let o11 = Math;
let n13 = o11.pow(4, 4);
const n14 = ~f1;
let b15 = !n14;
let b16 = !n13;
~4;
__probe("step", b16, b15, n14, n13, o11, n10);
// [binary]
var n18 = s2 | b16;
__probe("step", n18, b16, b15, n14, n13, o11);
// [string_concat_chain]
const s19 = "a";
var s20 = s19;
for (let i21 = 0; i21 < 6; i21++) {
    s20 += "b";
}
var n25 = Number(s20);
__probe("step", n25, s20, s19, n18, b16, b15);
function f26(p27, p28, ...p29) {
    let n32 = 4294967295;
    256 + 256;
    Math[4];
    var o36 = {
        __proto__: o11,
        m() {
            super.value ||= n25;
        },
    };
    o36["m"]();
    Math[-2] = null;
    const v40 = Symbol.Iterator;
    with (p29) {
    }
    return s19;
}
function f41(p42, p43) {
    const arr44 = [2.2250738585072014e-308, 3.0, 1000.0, 4503599627370496.0, 0.0];
    return 17n;
}
for (let i45 = 0; i45 < 10; i45++) {
    f26(n10, n13, o11, o11, o11);
}
for (let i48 = 0; i48 < 100; i48++) {
    var big50 = f41(4, s2);
}
__probe("warm", f41, f26, n25, s20, s19, n18);
f41(n10, s2);
f26(n25, n18, o11);
