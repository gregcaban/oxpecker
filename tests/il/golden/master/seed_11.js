// [builtin_function]
let f0 = Boolean;
// [null]
var v2 = null;
// [symbol]
let f5 = Symbol;
var v7 = f5("x");
__probe("step", v7, f5, v2, f0);
// [update]
var v8 = v2;
v8 ??= v2;
__probe("step", v8, v7, f5, v2, f0);
// [binary]
let n12 = parseInt | ("x" > v2);
__probe("step", n12, v8, v7, f5, v2, f0);
// [builtin_object_instance]
const arr15 = new Array(4);
// [property_assignment]
arr15.length = n12;
__probe("step", arr15, n12, v8, v7, f5, v2);
// [builtin_function]
var f16 = String;
__probe("step", f16, arr15, n12, v8, v7, f5);
function f17(p18, p19) {
    const arr21 = Array(parseInt, arr15[1024n], arr15);
    f5 ** f16;
    var f23 = function () {
        return f16;
    };
    var n24 = 0;
    var n25 = n24;
    return 4;
}
for (let i26 = 0; i26 < 10; i26++) {
    let b29 = i26 == 3;
    if (b29) {
        const o31 = Math;
        const n32 = 4;
        var n34 = o31.min(1, 1);
        var n35 = o31.round(n34);
        var b36 = !1;
        var n37 = o31.pow(n34, n34);
        const n38 = o31.sqrt(n35);
        const n39 = -b36;
        let n40 = o31.pow(n37, n34);
    }
    const n41 = f17("x", 3);
}
__probe("end", f17, f16, arr15, n12, v8, v7);
