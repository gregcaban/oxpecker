// [int_array]
let arr5 = [10, 8, 2];
__probe("step", arr5);
// [array]
[9, 1, 3221225472, 8, 10, 10, 65536, -8, -4, 2];
var arr8 = [];
__probe("step", arr8, arr5);
// [number_computation]
const n10 = 9007199254740992;
let n11 = 3221225471;
var n13 = Math.max(undefined, undefined);
Math.imul(n10, 0x3e8);
__probe("step", n11, n10, arr8, arr5);
// [type_test]
var s15 = typeof 0x3e8;
var b17 = s15 === "symbol";
__probe("step", b17, s15, n13, n11, n10, arr8);
// [typed_array]
let f18 = Uint8ClampedArray;
var o20 = new f18(23);
__probe("step", o20, f18, b17, s15, n13, n11);
// [number_to_string]
var s22 = (5e-324).toFixed(19);
__probe("step", s22, o20, f18, b17, s15, n13);
function f23(p24, p25, p26) {
    p26[null] = n13;
    let o28 = Object.setPrototypeOf(Math, arr8);
    const n29 = 0;
    var n30 = n29;
    return undefined;
}
for (let i31 = 0; i31 < 10; i31++) {
    var n34 = i31 % 10;
    let b36 = n34 == 0;
    if (b36) {
        let n38 = 4096;
        arr5[n38] = 23;
    }
    f23(arr5, s22, arr8);
}
__probe("end", f23, s22, o20, f18, b17, s15);
