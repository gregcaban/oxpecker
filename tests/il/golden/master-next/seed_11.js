// [bigint]
const big1 = 1024n;
// [null]
let v2 = null;
// [builtin_function]
const f4 = parseInt;
// [symbol]
const v7 = Symbol("x");
__probe("step", v7, f4, v2, big1);
// [update]
var v8 = v2;
v8 ??= v2;
__probe("step", v8, v7, f4, v2, big1);
function f9(p10 = v8, p11, ...p12) {
    var b13 = v2 == p10;
    const n14 = 0;
    var n15 = n14;
    return b13;
}
for (let i16 = 0; i16 < 100; i16++) {
    let b19 = i16 == 19;
    if (b19) {
    }
    f9(f4, "x");
}
__probe("end", f9, v8, v7, f4, v2, big1);
