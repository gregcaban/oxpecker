// [builtin_object_instance]
var f0 = Object;
var o1 = new f0();
// [integer]
var n2 = 0o400000000000000000;
// [float]
const n4 = 2.2250738585072014e-308;
// [boolean]
const b6 = false;
__probe("step", b6, n4, n2, o1, f0);
// [super_property_assignment]
var o8 = {
    __proto__: o1,
    m() {
        super[1] = false;
    },
};
var v10 = o8["m"]();
__probe("step", v10, o8, b6, n4, n2, o1);
// [number_computation]
let o12 = Math;
let n13 = 127;
var n15 = 1e-15;
let n16 = n13 / 127;
var n17 = +n13;
var n18 = o12.imul(n15, n13);
var n19 = n16 % f0;
__probe("step", n19, n18, n17, n16, n15, n13);
// [reassignment]
let v20 = v10;
v20 = n17;
__probe("step", v20, n19, n18, n17, n16, n15);
// [array]
var arr21 = [o1];
function f22(p23, p24, [p25 = parseFloat, p26] = arr21) {
    var s29 = ("m").replaceAll(/a/s, parseFloat);
    let n30 = 0;
    var n31 = n30;
    return n18;
}
for (let i32 = 0; i32 < 100; i32++) {
    const n34 = 24;
    const b35 = i32 == n34;
    if (b35) {
        var f37 = function (p38, p39, p40) {
            return n15;
        };
        f37(v10, f22, "m");
        const n42 = o12.pow?.(n15, n19);
        0.5 * 2;
    }
    f22(arr21, "m");
}
__probe("end", f22, arr21, v20, n19, n18, n17);
