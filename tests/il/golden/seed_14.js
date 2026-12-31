// [builtin_object_instance]
let o1 = new Date();
// [string]
let s2 = "Ë·";
// [boolean]
const b4 = true;
// [property_assignment]
o1.then = parseFloat;
__probe("step", b4, s2, o1);
// [element_update]
o1[-1] -= 0b1000110011000001;
__probe("step", b4, s2, o1);
// [number_conversion]
let f6 = parseFloat;
const n7 = f6(s2);
__probe("step", n7, f6, b4, s2, o1);
// [reassignment]
var n8 = 0b1000110011000001;
__probe("step", n8, n7, f6, b4, s2, o1);
n8 = n7;
__probe("step", n8, n7, f6, b4, s2, o1);
// [callback_property]
o1.valueOf = f6;
__probe("step", n8, n7, f6, b4, s2, o1);
// [update]
n8 ??= n8;
__probe("step", n8, n7, f6, b4, s2, o1);
var n9 = n7 << s2;
function f10(p11, p12 = Date, p13, p14) {
    const s15 = "length";
    const f16 = Set;
    var o17 = new f16();
    let n18 = 0;
    var n19 = n18;
    do {
        n19++;
    } while ((() => {
        const b23 = n19 < 10;
    return b23;
})());
    return parseFloat;
}
for (let i24 = 0; i24 < 100; i24++) {
    var f26 = f10(s2, parseFloat, Date, o1);
}
__probe("warm", f10, n9, n8, n7, f6, b4);
// [property_assignment]
o1.set = f10;
__probe("step", f10, n9, n8, n7, f6, b4);
// [java_overload]
var n28 = NaN;
const o29 = J;
try {
    var s31 = o29.over(n28);
} catch (e32) {
    const v33 = e32.name;
    var v34 = v33;
}
__probe("step", o29, n28, f10, n9, n8, n7);
// [update]
n8 &= n28;
__probe("step", o29, n28, f10, n9, n8, n7);
// [number_computation]
let n36 = 8;
var n38 = 4503599627370496.0 << f6;
let n39 = Math.trunc(n38);
const b40 = !n38;
var n41 = f6 - n39;
Math.max(n39, n9);
__probe("step", b40, n39, n38, n36, o29, n28);
// [builtin_object_instance]
0b11111111111111111111111111111110 << n41;
const f45 = Array;
var arr46 = new f45(11);
__probe("step", arr46, f45, n41, b40, n39, n38);
// [string]
let s47 = "\\";
__probe("step", s47, arr46, f45, n41, b40, n39);
let f48 = f10(Math, f45, f45, Math);
__probe("changed", f48, s47, arr46, f45, n41, b40);
