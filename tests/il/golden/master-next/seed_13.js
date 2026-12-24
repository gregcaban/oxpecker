// [builtin_object_instance]
var o1 = new WeakSet();
// [string]
let s2 = "-0";
// [callback_property]
o1.valueOf = WeakSet;
__probe("step", s2, o1);
// [negative_zero]
let n4 = 7;
let n5 = ~n4;
n4 = n5;
var n7 = -0;
let b11 = Object.is(n4 * 0, n7);
const b12 = b11;
var f13 = function (p14) {
    var n15 = 7;
    let n16 = n15;
    const n17 = n16 * p14;
    n16 = n17;
    let f18 = Object;
    let n19 = 0;
    const n20 = n16 * n19;
    let b23 = f18.is(n20, -0);
    return b23;
};
var n25 = -1;
const b26 = f13(n25);
const b27 = b26;
__probe("step", b27, b26, n25, f13, b12, b11);
// [type_test]
var s28 = typeof n7;
const s29 = "number";
var b30 = s28 === s29;
__probe("step", s29, s28, b27, b26, n25, f13);
// [for_in_loop]
for (let i31 in o1) {
}
__probe("step", b30, s29, s28, b27, b26, n25);
// [regexp_tree]
var o33 = /a/gy;
__probe("step", o33, b30, s29, s28, b27, b26);
// [computed_property_retrieval]
let v34 = o1[n25];
__probe("step", v34, o33, b30, s29, s28, b27);
// [trivial_function]
var f35 = function () {
    return 1;
};
__probe("step", f35, v34, o33, b30, s29, s28);
// [reassignment]
f13 = s28;
__probe("step", f35, v34, o33, b30, s29, s28);
function f36(p37, p38) {
    p38 = v34;
    const arr40 = [, b30, ...v34, ,];
    [7, b12, 0];
    var o44 = new Uint8ClampedArray(5);
    f13 |= s28;
    let o45 = /a/m;
    return n5;
}
function f46(p47, p48) {
    f13 = 0;
    var o50 = {
        __proto__: o33,
        m() {
            super[2] = v34;
        },
    };
    let s51 = "m";
    var v52 = o50[s51]();
    const arr53 = [b26, n25];
    let [v54, v55] = arr53;
    var o57 = {
        __proto__: o50,
        m() {
            super.has = v52;
        },
    };
    o57["m"]();
    return b11;
}
for (let i60 = 0; i60 < 10; i60++) {
    f36(n4, s28);
}
for (let i63 = 0; i63 < 10; i63++) {
    let b65 = f46(o33, v34);
}
__probe("warm", f46, f36, f35, v34, o33, b30);
f36(n7, f46(o33, v34));
