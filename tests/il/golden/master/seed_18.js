// [builtin_object_instance]
let n0 = 8;
var arr2 = new Array(n0);
// [bigint]
let big3 = 10n;
// [builtin_object_instance]
new WeakMap();
// [typed_array]
const o8 = new Float32Array(37);
__probe("step", o8, big3, arr2, n0);
// [numeric_local_type_flip]
var f9 = function (p10, p11) {
    let v13 = 0;
    let n14 = v13 / v13;
    v13 = n14;
    var n15 = 0;
    const n16 = p11 >>> n15;
    v13 = n16;
    v13 = p10 | 0;
    v13 = big3;
    var v19 = v13 + p11;
    v13 = v19;
    return [v13];
};
const arr21 = [];
const arr22 = arr21;
try {
    const arr25 = f9(10, 10);
    arr22.push(arr25);
} catch (e27) {
    const v28 = e27.name;
    arr22.push(v28);
}
const n30 = 3.0;
const n31 = 2.2250738585072014e-308;
try {
    arr22.push(f9(n30, n31));
} catch (e34) {
    arr22.push(e34.name);
}
const n37 = 1;
try {
    arr22.push(f9(f9, n37));
} catch (e40) {
    arr22.push(e40.name);
}
__probe("step", n37, n31, n30, arr22, arr21, f9);
// [bigint]
let big43 = 3471n;
__probe("step", big43, n37, n31, n30, arr22, arr21);
function f44(p45, p46, p47, p48) {
    var o51 = {
        __proto__: p48,
        m() {
            super.__proto__;
        },
    };
    var s52 = "m";
    var v53 = o51[s52]();
    p46 = v53;
    f9 = v53;
    let v54 = new.target;
    let n55 = 65536;
    const o56 = Math;
    let n58 = 0.0;
    let n59 = 37 >> n58;
    var n60 = n58 << 37;
    let n61 = n60 ?? n60;
    -n61;
    var n63 = o56.floor(n59);
    with (arr22) {
    }
    return arr2;
}
for (let i64 = 0; i64 < 10; i64++) {
    const arr66 = f44(arr22, Array, o8, arr22);
}
__probe("warm", f44, big43, n37, n31, n30, arr22);
// [property_assignment]
arr22.a = Array;
__probe("step", f44, big43, n37, n31, n30, arr22);
// [int_array]
let arr67 = [16, 6, -4];
__probe("step", arr67, f44, big43, n37, n31, n30);
f44(arr22, Array, f9, arr67);
