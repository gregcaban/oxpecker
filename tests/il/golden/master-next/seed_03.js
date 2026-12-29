// [bigint]
const big0 = 17n;
// [symbol]
let s2 = "'";
Symbol(s2);
var s5 = "1";
let v6 = Symbol.for(s5);
let v8 = Symbol.hasInstance;
// [null]
const v9 = null;
// [integer]
let n10 = 0b11111111111111111111111111111111;
__probe("step", n10, v9, v8, v6, s5, s2);
// [number_computation]
let o11 = Math;
var n13 = o11.pow(4, 4);
const n14 = ~Symbol;
!n14;
var b16 = !n13;
var n17 = ~4;
__probe("step", n14, n13, o11, n10, v9, v8);
// [binary]
var n18 = s2 | b16;
__probe("step", n18, n17, b16, n14, n13, o11);
// [numeric_local_type_flip]
function f19(p20, p21) {
    var n23 = 256;
    let o24 = Math;
    n23 = o24.imul(p21, n23);
    return [n23];
}
var arr27 = [];
var arr28 = arr27;
const n30 = 0;
try {
    const arr31 = f19(10, n30);
    arr28.push(arr31);
} catch (e33) {
    var v34 = e33.name;
    arr28.push(v34);
}
try {
    var arr38 = f19(1.5, 1000.0);
    var n39 = arr28.push(arr38);
} catch (e40) {
    arr28.push(e40.name);
}
try {
    var arr45 = f19(undefined, 3);
    let n46 = arr28.push(arr45);
} catch (e47) {
    arr28.push(e47.name);
}
__probe("step", n30, arr28, arr27, f19, n18, n17);
function f50(p51, p52, p53 = Symbol, p54) {
    p53(n17, 10, 10);
    var s57 = (1.5).toFixed();
    let b58 = s5 != s5;
    let n60 = 12;
    var o61 = new Uint32Array(n60);
    return v6;
}
function f62(p63, p64) {
    +n18;
    var o67 = {
        __proto__: o11,
        m() {
            super.toString = v8;
        },
    };
    o67["m"]();
    return o11;
}
for (let i70 = 0; i70 < 100; i70++) {
    let v72 = f50(arr27, arr28, f50, f62);
}
for (let i73 = 0; i73 < 100; i73++) {
    f62(s2, arr27);
}
__probe("warm", f62, f50, n30, arr28, arr27, f19);
let o76 = f62(f62, arr28);
f50(arr27, arr28, Symbol, n30);
__probe("end", o76, f62, f50, n30, arr28, arr27);
