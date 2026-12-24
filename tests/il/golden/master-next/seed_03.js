// [symbol]
var f1 = Symbol;
let s2 = "'";
f1(s2);
let f4 = Symbol;
var s5 = "1";
// [null]
f4.for(s5);
Symbol.hasInstance;
let v9 = null;
__probe("step", v9, s5, f4, s2, f1);
// [number_computation]
let o11 = Math;
var n13 = o11.pow(4, 4);
var n14 = ~f1;
let b15 = !n14;
var b16 = !n13;
~4;
__probe("step", b15, n14, n13, o11, v9, s5);
// [numeric_local_type_flip]
var n18 = s2 | b16;
function f19(p20, p21) {
    const n22 = 256;
    var n23 = n22;
    const n25 = Math.imul(p21, n23);
    n23 = n25;
    let arr26 = [n23];
    return arr26;
}
var arr27 = [];
var arr28 = arr27;
let n30 = 0;
try {
    var arr31 = f19(10, n30);
    const n32 = arr28.push(arr31);
} catch (e33) {
    let v34 = e33.name;
    let n35 = arr28.push(v34);
}
let n36 = 1.5;
var n37 = 1000.0;
try {
    var n39 = arr28.push(f19(n36, n37));
} catch (e40) {
    arr28.push(e40.name);
}
// [undefined]
let v43 = undefined;
// [numeric_local_type_flip]
try {
    arr28.push(f19(v43, 3));
} catch (e47) {
    const v48 = e47.name;
    arr28.push(v48);
}
__probe("step", v43, n37, n36, n30, arr28, arr27);
function f50(p51, p52, p53 = f4, p54) {
    p52[4];
    var o57 = {
        __proto__: arr27,
        m() {
            super.value ||= n18;
        },
    };
    const s58 = "m";
    o57[s58]();
    p51[-2] = v9;
    const n60 = Infinity;
    let n61 = 0;
    var n62 = n61;
    while ((() => {
        const n63 = 7;
        var b64 = n62 < n63;
    return b64;
})()) {
        let n66 = n62++;
    }
    p54.toString = p53;
    return n13;
}
// [builtin_object_instance]
let f68 = Array;
var arr69 = new f68(1);
function f70({a: {value: p71 = v9} = arr69}, p72, p73, {toJSON: p74, a: p75 = 4}) {
    let n76 = 0xffffffff;
    n13 & n76;
    return Symbol;
}
for (let i78 = 0; i78 < 100; i78++) {
    let n80 = f50(o11, arr69, f68, f19);
}
for (let i81 = 0; i81 < 10; i81++) {
    const f83 = f70(arr69, s5, arr69, o11);
}
__probe("warm", f70, arr69, f68, f50, v43, n37);
f70(arr27, s5, arr27, arr28);
f50(arr28, arr27, f50, 3);
