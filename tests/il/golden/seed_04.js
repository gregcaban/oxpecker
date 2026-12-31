// [undefined]
var v1 = undefined;
var n2 = v1 ** 0.5;
__probe("step", v1);
// [chained_reassignments]
let n3 = 0.5;
__probe("step", n3, n2, v1);
// [binary]
var n4 = v1 | 0.5;
__probe("step", n4, n3, n2, v1);
// [trivial_function]
n4 || v1;
var f6 = function () {
    return n4;
};
__probe("step", f6, n4, n3, n2, v1);
// [builtin_object_instance]
const o8 = new Date();
// [method_call]
var n9 = o8.getFullYear();
__probe("step", n9, o8, f6, n4, n3, n2);
// [reassignment]
n3 = 0.5;
__probe("step", n9, o8, f6, n4, n3, n2);
function f10({prototype: p11 = f6, x: p12, e: p13 = f6}, p14 = o8) {
    let o15 = /a+/;
    p14.valueOf = Date;
    const n16 = 10;
    var s17 = "";
    let s18 = o15.toString();
    return f6;
}
function f19({b: p20 = n3}, p21, p22, {a: p23 = n9} = o8) {
    var v24 = o8.a;
    v24[4];
    return n2;
}
for (let i26 = 0; i26 < 10; i26++) {
    const f28 = f10(o8, o8);
}
for (let i29 = 0; i29 < 10; i29++) {
    var arr31 = [];
    const n32 = f19(o8, arr31, Date, arr31);
}
__probe("warm", f19, f10, n9, o8, f6, n4);
// [array]
var arr33 = [n9];
const n34 = f19(o8, arr33, f19);
let f35 = f10(o8, arr33);
__probe("end", f35, n34, arr33, f19, f10, n9);
