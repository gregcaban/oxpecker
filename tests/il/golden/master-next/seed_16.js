// [bigint]
let big0 = 255n;
// [builtin_object_instance]
const o2 = new WeakMap();
// [typed_array_from]
var v6 = Float32Array["from"](o2, WeakMap);
var v7 = v6;
__probe("step", v7, v6, o2, big0);
// [typed_array]
var f8 = Float32Array.bind(o2);
var o11 = new Int16Array(29);
__probe("step", o11, f8, v7, v6, o2, big0);
// [integer]
const n12 = 0xbfffffff;
__probe("step", n12, o11, f8, v7, v6, o2);
function f13(p14, p15, p16 = "from") {
    let f18 = Date;
    var o19 = new f18();
    o19.toString = parseFloat;
    p15 = p16;
    p16 = p15;
    return p16;
}
function f21(p22, p23) {
    let arr24 = [v7, v7, "from", 29, Float32Array];
    var s25 = "keys";
    o11[s25]();
    const s27 = "true";
    var n29 = 55;
    new BigInt64Array(n29);
    const f31 = Date;
    const n36 = 999;
    const o38 = new f31(99, 1, 0, 24, n36, 999);
    let o39 = o38;
    return n36;
}
for (let i40 = 0; i40 < 10; i40++) {
    const s42 = f13(29, "from", "from");
}
for (let i43 = 0; i43 < 100; i43++) {
    f21(f21, n12);
}
__probe("warm", f21, f13, n12, o11, f8, v7);
const n46 = f21(f8, f13);
f13(n46, v6, "from");
__probe("end", n46, f21, f13, n12, o11, f8);
