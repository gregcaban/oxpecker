var n2 = undefined ** 0.5;
__probe("step");
// [chained_reassignments]
let n3 = 0.5;
__probe("step", n3, n2);
// [binary]
var n4 = undefined | 0.5;
__probe("step", n4, n3, n2);
let v5 = n4 || undefined;
__probe("step", v5, n4, n3, n2);
// [trivial_function]
var f6 = function () {
    return n4;
};
__probe("step", f6, v5, n4, n3, n2);
// [builtin_object_instance]
const f7 = Date;
var o8 = new f7();
// [method_call]
let n9 = o8.getFullYear();
__probe("step", n9, o8, f7, f6, v5, n4);
// [reassignment]
n3 = 0.5;
__probe("step", n9, o8, f7, f6, v5, n4);
// [builtin_object_instance]
var n10 = 0;
const arr12 = new Array(n10);
const o14 = new Object();
function f15({prototype: {a: p16, [v5]: p17} = arr12, x: p18 = Array, e: p19, ...p20} = o14, p21) {
    return p19;
}
function f23(p24, ...p25) {
    const f26 = BigInt64Array;
    let n27 = 60;
    var o28 = new f26(n27);
    var s29 = "0.5 << 0.5;\nvar o31 = {};\nvar o32 = {};\nvar o33 = {};\nvar o34 = {};\no31.a = undefined;\no32.a = o34;\no32.d = o34;\no33.a = o31;\no33.d = v5;\no33.m = arr12;\no34.a = s29;\no34.d = f26;\no34.y = f6;\n";
    let v36 = eval(s29);
    o8[-1] = v5;
    return p25;
}
for (let i38 = 0; i38 < 10; i38++) {
    var v40 = f15(o8, o14);
}
for (let i41 = 0; i41 < 100; i41++) {
    var arr43 = [n2, o14];
    f23(arr12, arr43, arr43, arr43);
}
__probe("warm", f23, f15, o14, arr12, n10, n9);
f23(arr12);
let v46 = f15(arr12, arr12);
__probe("end", v46, f23, f15, o14, arr12, n10);
