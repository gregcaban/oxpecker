// [builtin_object_instance]
var o1 = new Object();
// [builtin_function]
let f3 = parseFloat;
__probe("step", f3, o1);
// [super_property_assignment]
var o8 = {
    __proto__: o1,
    m() {
        super[1] = false;
    },
};
let s9 = "m";
let v10 = o8[s9]();
__probe("step", v10, s9, o8, f3, o1);
// [integer]
var n11 = 0x20000000000000;
__probe("step", n11, v10, s9, o8, f3, o1);
// [number_computation]
const o12 = Math;
var n16 = 127 / 127;
var n17 = +127;
let n18 = o12.imul(1e-15, 127);
var n19 = n16 % Object;
__probe("step", n18, n17, n16, o12, n11, v10);
// [reassignment]
let v20 = v10;
v20 = n17;
__probe("step", v20, n19, n18, n17, n16, o12);
// [array]
var arr21 = [0o400000000000000000, 0o400000000000000000, v10, n16, false];
function f22(p23, p24, [p25 = f3, p26] = arr21) {
    const arr27 = [...arr21, n11];
    var arr28 = arr27;
    var n31 = 0;
    return n19;
}
for (let i32 = 0; i32 < 10; i32++) {
    if (i32 == 3) {
    }
    const n37 = f22(arr21, s9, arr21);
}
__probe("end", f22, arr21, v20, n19, n18, n17);
