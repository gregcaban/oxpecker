// [builtin_object_instance]
const o1 = new WeakSet();
// [callback_property]
o1.valueOf = WeakSet;
__probe("step", o1);
// [negative_zero]
let n4 = 7;
var n5 = ~n4;
n4 = n5;
let n7 = -0;
let n9 = 0;
const b12 = Object.is(n4 * n9, n7);
var f13 = function (p14) {
    var n15 = 7;
    let n16 = n15;
    let n17 = n16 * p14;
    n16 = n17;
    const n19 = 0;
    let b23 = Object.is(n16 * n19, -0);
    return b23;
};
var n25 = -1;
const b26 = f13(n25);
const b27 = b26;
__probe("step", b27, b26, n25, f13, b12, n9);
// [type_test]
var s28 = typeof n7;
let s29 = "number";
var b30 = s28 === s29;
__probe("step", s29, s28, b27, b26, n25, f13);
// [for_in_loop]
for (let i31 in o1) {
}
__probe("step", b30, s29, s28, b27, b26, n25);
// [regexp_tree]
let o33 = /a/gy;
__probe("step", o33, b30, s29, s28, b27, b26);
// [computed_property_retrieval]
var v34 = o1[n25];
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
    let arr39 = [, b30, ...v34, ,];
    const arr40 = arr39;
    [7, b12, n9];
    new Uint8Array(5);
    f13 |= s28;
    var o45 = /a/m;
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
    const v52 = o50[s51]();
    let [v54, v55] = [b26, n25];
    var n56 = 0o7;
    var arr57 = [p47, b12, n5, v54];
    let f58 = Set;
    var o59 = new f58(arr57);
    let o60 = o59;
    const n61 = 4294967295;
    return b27;
}
for (let i62 = 0; i62 < 100; i62++) {
    const n64 = f36(0, f13);
}
for (let i65 = 0; i65 < 10; i65++) {
    f46(o33, WeakSet);
}
__probe("warm", f46, f36, f35, v34, o33, b30);
var b68 = f46(o1, WeakSet);
f36(n25, b27);
__probe("end", b68, f46, f36, f35, v34, o33);
