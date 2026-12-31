// [builtin_object_instance]
var f1 = Array;
var arr2 = new f1(8);
let f4 = WeakMap;
var o5 = new f4();
// [array_holes]
var arr6 = [, , , f4, 8];
var v7 = arr6;
__probe("step", v7, arr6, o5, f4, arr2, f1);
// [typed_array]
var arr8 = f1(o5, f4, arr6);
var o11 = new Uint16Array(26);
__probe("step", o11, arr8, v7, arr6, o5, f4);
// [constructor_call]
const o12 = new f4(o5, 26, o11);
__probe("step", o12, o11, arr8, v7, arr6, o5);
// [date_from_parts]
const n14 = 99;
let n15 = 5;
var n16 = 1;
const n17 = 999;
var o20 = new Date(n14, n15, n16, n17, 1000, 59);
const o21 = o20;
// [date_fields]
const n22 = o21.getUTCDay();
const n23 = n22;
__probe("step", n23, n22, o21, o20, n17, n16);
var arr24 = [-4, 1, -7, 3, 1, 9007199254740991, 255, 255];
function f25(p26, {message: p27 = 1000}) {
    [1000000000000.0, 2.0, 4503599627370496.0, 1000.0, 1000000000.0, 9007199254740992.0, 4503599627370496.0, 0.0, 0.1, 1.0];
    throw o20;
    const arr29 = new f1();
    return p27;
}
for (let i30 = 0; i30 < 10; i30++) {
    f25(v7, arr2);
}
__probe("warm", f25, arr24, n23, n22, o21, o20);
// [property_update]
arr24.length &= n23;
__probe("step", f25, arr24, n23, n22, o21, o20);
// [computed_property_update]
o20[Uint16Array] |= n14;
__probe("step", f25, arr24, n23, n22, o21, o20);
// [reassignment]
v7 = Date;
__probe("step", f25, arr24, n23, n22, o21, o20);
// [integer]
const n33 = 0b110111101;
__probe("step", n33, f25, arr24, n23, n22, o21);
// [super_property_update]
var o35 = {
    __proto__: o5,
    m() {
        super.__proto__ ??= n23;
    },
};
const v37 = o35["m"]();
__probe("step", v37, o35, n33, f25, arr24, n23);
const v38 = f25(arr8, o5);
__probe("changed", v38, v37, o35, n33, f25, arr24);
