// [boolean]
var b1 = false;
// [float]
let n2 = 5e-324;
// [boolean]
let b3 = false;
// [negative_number]
var n6 = -3221225472;
__probe("step", n6, b3, n2, b1);
// [builtin_object_instance]
var f7 = Date;
var o8 = new f7();
// [property_assignment]
o8.e = b1;
__probe("step", o8, f7, n6, b3, n2, b1);
// [super_property_update]
var o10 = {
    __proto__: o8,
    m() {
        super.name &= n2;
    },
};
var v12 = o10["m"]();
__probe("step", o10, o8, f7, n6, b3, n2);
// [computed_property_retrieval]
const v13 = o8[o8];
__probe("step", v13, v12, o10, o8, f7, n6);
// [float_array]
let arr14 = [4503599627370496.0, 2.0];
__probe("step", arr14, v13, v12, o10, o8, f7);
// [array]
let arr16 = [];
__probe("step", arr16, arr14, v13, v12, o10, o8);
// [number_computation]
var n19 = 3221225471;
let n20 = 0.0;
Math.max(n6, n6);
Math.imul(9007199254740992, v13);
__probe("step", n20, n19, arr16, arr14, v13, v12);
function f23(p24, p25 = arr16) {
    const n26 = 0o1041;
    var n27 = 0;
    var n28 = n27;
    return v12;
}
for (let i29 = 0; i29 < 100; i29++) {
    const b32 = i29 == 99;
    if (b32) {
    }
    const v34 = f23(arr16, arr14);
}
__probe("end", f23, n20, n19, arr16, arr14, v13);
