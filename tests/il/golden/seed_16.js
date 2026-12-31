// [bigint]
var big0 = 255n;
// [builtin_object_instance]
var f1 = WeakMap;
var o2 = new f1();
// [computed_super_property]
var o6 = {
    __proto__: o2,
    m() {
        super[f1];
    },
};
let v8 = o6["m"]();
__probe("step", v8, o6, o2, f1, big0);
// [binary]
var n9 = o6 | f1;
__probe("step", n9, v8, o6, o2, f1, big0);
var n10 = "m" / f1;
__probe("step", n10, n9, v8, o6, o2, f1);
// [integer]
const n11 = 0x3fffffff;
__probe("step", n11, n10, n9, v8, o6, o2);
function f12(p13, p14, p15) {
    o6.done--;
    return p15;
}
function f17(p18, p19, p20, ...p21) {
    let arr23 = [4, -2, 5, 7, 10, 6, 2147483647, 4, 10, -9];
    p21.valueOf = f12;
    var f24 = function () {
        return v8;
    };
    let f25 = ArrayBuffer;
    var o27 = new f25(12);
    var o28 = o27;
    var o31 = new Float32Array(o28, 8);
    var o32 = o31;
    var n34 = o32.length;
    return p21;
}
for (let i35 = 0; i35 < 10; i35++) {
    const s37 = f12(f12, i35, "m");
}
for (let i38 = 0; i38 < 10; i38++) {
    var arr40 = f17(n10, "m", v8, v8, v8);
}
__probe("warm", f17, f12, n11, n10, n9, v8);
let arr41 = f17(n10, "m", n9);
var s42 = f12(f17, n9, "m");
__probe("end", s42, arr41, f17, f12, n11, n10);
