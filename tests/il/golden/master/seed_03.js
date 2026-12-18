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
function f50(p51, p52, p53, p54) {
    var o55 = new f19(n17, n18);
    o55[4];
    var v57 = p53(n18, n30, n30);
    var f58 = function (p59, p60, p61) {
        return v57;
    };
    let v62 = f58(s5, arr27, 1000.0);
    f58 = Symbol;
    return p53;
}
function f63(p64, ...p65) {
    n18 * n18;
    var o68 = {
        __proto__: o11,
        m() {
            super.toString = v8;
        },
    };
    let s69 = "m";
    var v70 = o68[s69]();
    return o11;
}
for (let i71 = 0; i71 < 100; i71++) {
    f50(arr27, arr28, f50, f63);
}
for (let i74 = 0; i74 < 100; i74++) {
    f63(arr27, 4);
}
__probe("warm", f63, f50, n30, arr28, arr27, f19);
f63(arr28, 1000.0);
let f78 = f50(arr27, arr28, Symbol, n30);
__probe("end", f78, f63, f50, n30, arr28, arr27);
