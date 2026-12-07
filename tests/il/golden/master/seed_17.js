// [boolean]
var b1 = false;
var b3 = false;
var arr5 = [10, 8, 2];
__probe("step", b3, b1);
// [int_array]
var arr6 = [9, 1, 3221225472, 8, 10, 10, 65536, -8, -4, 2];
__probe("step", arr6, arr5, b3, b1);
// [integer]
let n7 = 0x3e8;
__probe("step", n7, arr6, arr5, b3, b1);
// [array]
const arr8 = [];
__probe("step", arr8, n7, arr6, arr5, b3, b1);
// [number_computation]
let n11 = 3221225471;
let n13 = Math.max(undefined, undefined);
let n14 = Math.imul(9007199254740992, n7);
__probe("step", n14, n13, n11, arr8, n7, arr6);
// [type_test]
var s15 = typeof n7;
let s16 = "symbol";
s15 === s16;
__probe("step", s16, s15, n14, n13, n11, arr8);
// [typed_array]
var o20 = new Uint8ClampedArray(23);
__probe("step", o20, s16, s15, n14, n13, n11);
// [reassignment]
let arr21 = arr8;
arr21 = arr8;
__probe("step", arr21, o20, s16, s15, n14, n13);
function f22(p23, p24, p25, p26) {
    var n28 = 0;
    return s15;
}
for (let i29 = 0; i29 < 10; i29++) {
    var n32 = i29 % 5;
    let n33 = 0;
    if (n32 == n33) {
        undefined % arr6;
        var o38 = {
            __proto__: arr5,
            m() {
                super.done >>>= n33;
            },
        };
        o38["m"]();
    }
    const s41 = f22(s15, o20, n7, f22);
}
__probe("end", f22, arr21, o20, s16, s15, n14);
