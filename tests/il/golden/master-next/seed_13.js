// [builtin_object_instance]
var o1 = new WeakSet();
// [callback_property]
o1.valueOf = WeakSet;
__probe("step", o1);
// [negative_zero]
let n4 = 7;
const n5 = ~n4;
n4 = n5;
var n7 = -0;
var f8 = Object;
var b11 = f8.is(n4 * 0, n7);
const b12 = b11;
var f13 = function (p14) {
    let n16 = 7;
    n16 = n16 * p14;
    var n20 = n16 * 0;
    let n22 = -0;
    return Object.is(n20, n22);
};
var n25 = -1;
const b27 = f13(n25);
__probe("step", b27, n25, f13, b12, b11, f8);
// [type_test]
const s28 = typeof n7;
const s29 = "number";
s28 === s29;
__probe("step", s29, s28, b27, n25, f13, b12);
// [for_in_loop]
for (let i31 in o1) {
}
__probe("step", s29, s28, b27, n25, f13, b12);
// [regexp_tree]
var o33 = /a/gy;
__probe("step", o33, s29, s28, b27, n25, f13);
// [computed_property_update]
var v34 = o1[n25];
o33[WeakSet] -= 0;
__probe("step", v34, o33, s29, s28, b27, n25);
var v35 = o33[-2];
function f36(p37 = f13, p38) {
    p38 /= p38;
    v35.length = 4294967294;
    return p38;
}
function f40(p41, p42, p43, p44) {
    f36 |= f36;
    var n45 = n25 & f36;
    return b11;
}
for (let i46 = 0; i46 < 100; i46++) {
    f36(n25);
}
for (let i49 = 0; i49 < 100; i49++) {
    let arr51 = [];
    f40(arr51, "-0", n25, f40);
}
__probe("warm", f40, f36, v35, v34, o33, s29);
const b54 = f40([b11], s28, 1, WeakSet);
var v55 = f36(s29, 7, v34);
__probe("end", v55, b54, f40, f36, v35, v34);
