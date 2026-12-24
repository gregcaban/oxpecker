// [bigint]
let big1 = 1024n;
// [null]
const v2 = null;
// [builtin_function]
const f4 = parseInt;
// [symbol]
const f5 = Symbol;
var s6 = "x";
var v7 = f5(s6);
__probe("step", s6, f5, f4, v2, big1);
// [update]
var v8 = v2;
v8 ??= v2;
__probe("step", v8, v7, s6, f5, f4, v2);
function f9(p10 = v8, p11, ...p12) {
    {
        const v15 = new.target?.(p10);
    }
    var n17 = 0;
    return p12;
}
L19: for (let i18 = 0; i18 < 10; i18++) {
    let n21 = i18 % 5;
    var n22 = 0;
    if (n21 == n22) {
        break L19;
        let o26 = new Map();
        o26[10] = v7;
    }
    f9(n21, s6);
}
__probe("end", f9, v8, v7, s6, f5, f4);
