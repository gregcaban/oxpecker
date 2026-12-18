// [builtin_object_instance]
const o1 = new WeakSet();
// [callback_property]
o1.valueOf = WeakSet;
__probe("step", o1);
// [negative_zero]
var n3 = 7;
let n4 = n3;
var n5 = ~n4;
n4 = n5;
let n6 = 0;
var n7 = -n6;
let f8 = Object;
var n9 = 0;
const b12 = f8.is(n4 * n9, n7);
var f13 = function (p14) {
    let n16 = 7;
    n16 = n16 * p14;
    const n20 = n16 * 0;
    var b23 = Object.is(n20, -0);
    return b23;
};
var n25 = -1;
const b26 = f13(n25);
const b27 = b26;
__probe("step", b27, b26, n25, f13, b12, n9);
// [type_test]
var s28 = typeof n7;
let b30 = s28 === "number";
__probe("step", b30, s28, b27, b26, n25, f13);
// [for_in_loop]
for (let i31 in o1) {
}
__probe("step", b30, s28, b27, b26, n25, f13);
// [regexp_tree]
var o33 = /a/gy;
__probe("step", o33, b30, s28, b27, b26, n25);
// [trivial_function]
o1[n25];
var f35 = function () {
    return 1;
};
__probe("step", f35, o33, b30, s28, b27, b26);
// [reassignment]
f13 = s28;
__probe("step", f35, o33, b30, s28, b27, b26);
function f36(p37, p38) {
    /(?<=a)b/y;
    var arr40 = [0.0, 5e-324, 1e-15, 1.7976931348623157e+308, 1.5, 9007199254740992.0, 1.5, 4503599627370496.0, 1.7976931348623157e+308, 0.0];
    var o42 = ("number").matchAll(/a/gm);
    const f43 = Array;
    var arr44 = f43.from(o42);
    let arr45 = arr44;
    return f43;
}
function f46(p47, p48) {
    delete o33[n5];
    return n6;
}
for (let i50 = 0; i50 < 100; i50++) {
    const f52 = f36(1, WeakSet);
}
for (let i53 = 0; i53 < 10; i53++) {
    var n55 = f46(f35, o33);
}
__probe("warm", f46, f36, f35, o33, b30, s28);
var n56 = f46(f46, o33);
const f57 = f36(n5, "number");
__probe("end", f57, n56, f46, f36, f35, o33);
