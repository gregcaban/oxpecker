// [float]
let n0 = 0.5;
// [binary]
var n2 = undefined ** n0;
__probe("step", n2, n0);
// [chained_reassignments]
let n3 = n0;
__probe("step", n3, n2, n0);
// [binary]
var n4 = undefined | n0;
__probe("step", n4, n3, n2, n0);
var v5 = n4 || undefined;
__probe("step", v5, n4, n3, n2, n0);
// [trivial_function]
var f6 = function () {
    return n4;
};
__probe("step", f6, v5, n4, n3, n2, n0);
// [builtin_object_instance]
const o8 = new Date();
// [method_call]
var n9 = o8.getFullYear();
__probe("step", n9, o8, f6, v5, n4, n3);
// [reassignment]
n3 = n0;
__probe("step", n9, o8, f6, v5, n4, n3);
// [builtin_object_instance]
let arr12 = new Array(0);
var f13 = Object;
var o14 = new f13();
function f15({prototype: {a: p16, [v5]: p17} = arr12, x: p18 = Array, e: p19, ...p20} = o14, p21) {
    const n22 = 1.5;
    return p19;
}
function f23(p24, ...p25) {
    let f26 = BigInt64Array;
    var o28 = new f26(60);
    for (let i29 in o14) {
    }
    return 60;
}
for (let i31 = 0; i31 < 100; i31++) {
    f15(o8, o8);
}
for (let i34 = 0; i34 < 10; i34++) {
    let n36 = f23(arr12);
}
__probe("warm", f23, f15, o14, f13, arr12, n9);
// [array]
var arr37 = [f15];
f23(arr12, arr37, arr37, arr37);
f15(arr12, o8);
__probe("end", arr37, f23, f15, o14, f13, arr12);
