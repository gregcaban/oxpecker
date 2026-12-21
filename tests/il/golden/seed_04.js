// [undefined]
const v1 = undefined;
var n2 = v1 ** 0.5;
__probe("step", v1);
// [chained_reassignments]
let n3 = 0.5;
__probe("step", n3, n2, v1);
// [binary]
var n4 = v1 | 0.5;
__probe("step", n4, n3, n2, v1);
var v5 = n4 || v1;
__probe("step", v5, n4, n3, n2, v1);
// [trivial_function]
var f6 = function () {
    return n4;
};
__probe("step", f6, v5, n4, n3, n2, v1);
// [builtin_object_instance]
var f7 = Date;
const o8 = new f7();
// [method_call]
let n9 = o8.getFullYear();
__probe("step", n9, o8, f7, f6, v5, n4);
// [reassignment]
n3 = 0.5;
__probe("step", n9, o8, f7, f6, v5, n4);
function f10({prototype: p11 = f6, x: p12, e: p13 = f6}, p14 = o8) {
    return f7;
}
function f16(p17, {valueOf: p18, then: p19}) {
    var f20 = function (p21, p22) {
        p21(v5);
        var v24 = p22(o8);
    };
    let o26 = new Promise(f20);
    var o27 = o26;
    var f29 = function (p30, p31) {
        return p30;
    };
    const arr33 = [o27, v5];
    const o35 = Map.groupBy(arr33, f29);
    const s36 = "-0";
    var n37 = 10;
    try {
        let s38 = n2.toExponential(n37);
        var s39 = s38;
    } catch (e40) {
        __probe("catch", e40, n37, s36, o35, arr33, f29);
    }
    return Map;
}
for (let i41 = 0; i41 < 100; i41++) {
    f10(o8, o8);
}
for (let i44 = 0; i44 < 10; i44++) {
    const s46 = "\\";
    f16(s46, o8);
}
__probe("warm", f16, f10, n9, o8, f7, f6);
// [string]
const s48 = "VÃÆÌ򻹏ã";
f16(s48, o8);
const f50 = f10(o8, o8);
__probe("end", f50, s48, f16, f10, n9, o8);
