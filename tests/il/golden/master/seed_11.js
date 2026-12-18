// [null]
const v2 = null;
// [builtin_function]
let f4 = parseInt;
// [symbol]
let s6 = "x";
var v7 = Symbol(s6);
__probe("step", v7, s6, f4, v2);
// [update]
var v8 = v2;
v8 ??= v2;
__probe("step", v8, v7, s6, f4, v2);
function f9(p10, p11, ...p12) {
    [];
    let s14 = p12 ? s6 : p11;
    s14 + s14;
    var s17 = "true";
    const v18 = Symbol(s17);
    var n19 = 0b1101100011001000 & v2;
    var n21 = 0;
    return 0b1101100011001000;
}
for (let i22 = 0; i22 < 100; i22++) {
    var b25 = i22 == 98;
    if (b25) {
        b25 < Symbol;
        98 > 98 ? 98 : 98;
    }
    f9(i22, s6, v7);
}
__probe("end", f9, v8, v7, s6, f4, v2);
