// [bigint]
let big0 = 17n;
// [symbol]
const v3 = Symbol("'");
var v6 = Symbol.for("1");
let f7 = Symbol;
f7.hasInstance;
__probe("step", f7, v6, v3, big0);
// [number_computation]
var n13 = Math.pow(4, 4);
const n14 = ~Symbol;
!n14;
var b16 = !n13;
~4;
__probe("step", b16, n14, n13, f7, v6, v3);
// [binary]
var n18 = "'" | b16;
__probe("step", n18, b16, n14, n13, f7, v6);
// [numeric_local_type_flip]
function f19(p20, p21) {
    var n22 = 256;
    var n23 = n22;
    const o24 = Math;
    const n25 = o24.imul(p21, n23);
    n23 = n25;
    return [n23];
}
const arr27 = [];
var arr28 = arr27;
let n29 = 10;
let n30 = 0;
try {
    let n32 = arr28.push(f19(n29, n30));
} catch (e33) {
    var v34 = e33.name;
    let n35 = arr28.push(v34);
}
let n37 = 1000.0;
try {
    const arr38 = f19(1.5, n37);
    let n39 = arr28.push(arr38);
} catch (e40) {
    var v41 = e40.name;
    arr28.push(v41);
}
try {
    let arr45 = f19(undefined, 3);
    let n46 = arr28.push(arr45);
} catch (e47) {
    var v48 = e47.name;
    arr28.push(v48);
}
__probe("step", n37, n30, n29, arr28, arr27, f19);
function f50(p51, p52, p53 = Symbol, p54) {
    var v55 = p52[4];
    var o57 = {
        __proto__: arr27,
        m() {
            super.value ||= n18;
        },
    };
    var s58 = "m";
    o57[s58]();
    p51[-2] = null;
    const n60 = Infinity;
    var n61 = 0;
    var n62 = n61;
    while ((() => {
        const n63 = 7;
    return n62 < n63;
})()) {
        n62++;
    }
    p54.toString = p53;
    return n13;
}
// [array]
let arr67 = [];
function f68({a: [, p69] = arr67} = arr28, p70, p71, p72) {
    var s73 = "९";
    var n74 = 10;
    try {
        var s75 = (4).toString(n74);
        const s76 = s75;
    } catch (e77) {
        __probe("catch", e77, n74, s73, p72, p71, p70);
    }
    p71[4];
    /([^\saa-zA-Z]\{{0}?[a-cc1\w]|(?<=[^a-c\u03B1-\u03C9]\s.(?:))\u017F[^\dcx\S]{0}?|(?:(?:\1)){2,}(?=\s\B\^|Z$_\{))/y;
    let v81 = b16 ?? arr67;
    p72[4] = p72;
    return n37;
}
for (let i82 = 0; i82 < 10; i82++) {
    let n84 = f50(arr67, arr28, f19, "1");
}
for (let i85 = 0; i85 < 100; i85++) {
    var n87 = f68(arr27, "1", Math, arr67);
}
__probe("warm", f68, arr67, f50, n37, n30, n29);
let n88 = f68(arr27, "'", arr67, arr28);
f50(Math, Math, Symbol, n18);
__probe("end", n88, f68, arr67, f50, n37, n30);
