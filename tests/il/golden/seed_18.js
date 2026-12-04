// [builtin_object_instance]
var f1 = Array;
var arr2 = new f1(8);
let f4 = WeakMap;
var o5 = new f4();
// [typed_array]
let n7 = 37;
var o8 = new Float64Array(n7);
__probe("step", o8, n7, o5, f4, arr2, f1);
// [negative_zero]
var n10 = 0;
const n12 = -0;
const n14 = 0;
let n15 = n10 * n14;
var b16 = Object.is(n15, n12);
const b17 = b16;
var f18 = function (p19) {
    var n21 = 7;
    var n22 = n21 * p19;
    n21 = n22;
    const n24 = 0;
    const n25 = n21 * n24;
    const b28 = Object.is(n25, -0);
    return b28;
};
const n30 = -1;
const b32 = f18(n30);
__probe("step", b32, n30, f18, b17, b16, n15);
// [element_assignment]
arr2[1] = n12;
__probe("step", b32, n30, f18, b17, b16, n15);
function f33(p34, p35) {
    const b36 = n7 > 0;
    var n37 = b36 ? n7 : 0;
    var n39 = ([2147483647, 3221225471, 7, 10, 8, -7, 255, 127, 4])[0];
    n10 = 1;
    const v41 = o5 ?? n7;
    [n37, n39, f1, f18, 8];
    return n39;
}
for (let i44 = 0; i44 < 100; i44++) {
    f33(n30, f1);
}
__probe("warm", f33, b32, n30, f18, b17, b16);
// [primitive_method_call]
let s48 = ("").concat(0);
__probe("step", s48, f33, b32, n30, f18, b17);
// [computed_property_retrieval]
n30.toSource(s48);
var v50 = o8[0];
__probe("step", v50, s48, f33, b32, n30, f18);
// [integer]
let n52 = 0b110111101;
__probe("step", n52, v50, s48, f33, b32, n30);
// [super_property_update]
var o54 = {
    __proto__: arr2,
    m() {
        super.__proto__ ??= n30;
    },
};
let s55 = "m";
const v56 = o54[s55]();
__probe("step", v56, s55, o54, n52, v50, s48);
f33(n15, f1);
