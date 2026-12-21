// [symbol]
let s2 = "'";
let v3 = Symbol(s2);
const f4 = Symbol;
var s5 = "1";
const v6 = f4.for(s5);
const f7 = Symbol;
const v8 = f7.hasInstance;
// [null]
const v9 = null;
__probe("step", v9, v8, f7, v6, s5, f4);
// [number_computation]
let n13 = Math.pow(4, 4);
var n14 = ~Symbol;
var b15 = !n14;
const b16 = !n13;
var n17 = ~4;
__probe("step", b16, b15, n14, n13, v9, v8);
// [property_site_shape_change]
s2 | b16;
var o20 = { length: 0 };
let o21 = o20;
var f22 = function (p23) {
    var v24 = p23.length;
    return v24 + 1;
};
var arr27 = [];
var arr28 = arr27;
for (let i29 = 0; i29 < 3; i29++) {
    const v31 = f22(o21);
    arr28.push(v31);
}
var f33 = () => {
    return 1.7976931348623157e+308;
};
Object.defineProperty(o21, "length", { configurable: true, get: f33 });
const v35 = f22(o21);
var n36 = arr28.push(v35);
__probe("step", n36, v35, f33, arr28, arr27, f22);
function f37(p38, p39, ...p40) {
    let v41 = f7(n13, Symbol);
    return b15;
}
function f43(p44, p45, p46) {
    let n49 = 0;
    do {
        Math ?? p46;
        n49++;
    } while ((() => {
        const b54 = n49 < 2;
    return b54;
})());
    return Symbol;
}
for (let i55 = 0; i55 < 10; i55++) {
    f37(n36, 0, v8, Math, Math);
}
for (let i58 = 0; i58 < 10; i58++) {
    const f60 = f43(arr28, f7, n17);
}
__probe("warm", f43, f37, n36, v35, f33, arr28);
f43(o21, f33, n36);
var b62 = f37(0, 4, o21, o20);
__probe("end", b62, f43, f37, n36, v35, f33);
