// [binary]
const n2 = undefined ** 0.5;
__probe("step", n2);
// [chained_reassignments]
let n3 = 0.5;
__probe("step", n3, n2);
// [binary]
const n4 = undefined | 0.5;
__probe("step", n4, n3, n2);
// [trivial_function]
var v5 = n4 || undefined;
var f6 = function () {
    return n4;
};
__probe("step", f6, v5, n4, n3, n2);
// [builtin_object_instance]
let f7 = Date;
let o8 = new f7();
// [method_call]
const n9 = o8.getFullYear();
__probe("step", n9, o8, f7, f6, v5, n4);
// [reassignment]
n3 = 0.5;
__probe("step", n9, o8, f7, f6, v5, n4);
// [builtin_object_instance]
var n10 = 0;
const f11 = Array;
var arr12 = new f11(n10);
let f13 = Object;
var o14 = new f13();
function f15({prototype: {a: p16, [v5]: p17} = arr12, x: p18 = f11, e: p19, ...p20} = o14, p21) {
    const n22 = --n3;
    return p19;
}
function f23(p24, ...p25) {
    let o26 = globalThis;
    return undefined;
}
for (let i27 = 0; i27 < 10; i27++) {
    f15(o8, o8);
}
for (let i30 = 0; i30 < 100; i30++) {
    var arr32 = [];
    f23(arr12, arr32, arr32, arr32);
}
__probe("warm", f23, f15, o14, f13, arr12, f11);
f23(arr12);
var v35 = f15(arr12, o8);
__probe("end", v35, f23, f15, o14, f13, arr12);
