// [symbol]
const f1 = Symbol;
var s2 = "'";
var v3 = f1(s2);
const s5 = "1";
Symbol.for(s5);
let f7 = Symbol;
// [integer]
f7.hasInstance;
var n10 = 0b11111111111111111111111111111111;
__probe("step", n10, f7, s5, v3, s2, f1);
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
// [property_site_shape_change]
const n19 = 0;
let o21 = { length: n19 };
var f22 = function (p23) {
    var v26 = p23.length + 1;
    return v26;
};
var arr27 = [];
var arr28 = arr27;
for (let i29 = 0; i29 < 3; i29++) {
    let v31 = f22(o21);
    arr28.push(v31);
}
var f33 = () => {
    return 1.7976931348623157e+308;
};
Object.defineProperty(o21, "length", { configurable: true, get: f33 });
var n36 = arr28.push(f22(o21));
__probe("step", n36, f33, arr28, arr27, f22, o21);
function f37(p38, p39, ...p40) {
    const n42 = 256;
    const n43 = 4294967295;
    n42 + n42;
    var v45 = Math[4];
    var o47 = {
        __proto__: o21,
        m() {
            super.value ||= n36;
        },
    };
    o47["m"]();
    arr28[0] = n10;
    var v51 = Symbol.Iterator;
    var n52 = 0;
    var n53 = n52;
    while (n53 < 7) {
        n53++;
    }
    return arr27;
}
function f58(p59, p60) {
    var arr61 = [2.2250738585072014e-308, 3.0, 1000.0, 4503599627370496.0, 0.0];
    return 17n;
}
for (let i62 = 0; i62 < 10; i62++) {
    let arr64 = f37(n10, n13, o21, arr27, arr28);
}
for (let i65 = 0; i65 < 100; i65++) {
    f58(4, s2);
}
__probe("warm", f58, f37, n36, f33, arr28, arr27);
f58(n10, v3);
f37(n36, n19, o21);
