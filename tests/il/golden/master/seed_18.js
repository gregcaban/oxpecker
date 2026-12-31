// [builtin_object_instance]
var n0 = 8;
new Array(n0);
// [bigint]
let big3 = 10n;
// [builtin_object_instance]
var o5 = new WeakMap();
// [array_holes]
let arr6 = [, , , WeakMap, n0];
var arr7 = arr6;
__probe("step", arr7, arr6, o5, big3, n0);
// [typed_array]
var arr8 = Array(o5, WeakMap, arr6);
const o11 = new Int32Array(26);
__probe("step", o11, arr8, arr7, arr6, o5, big3);
// [constructor_call]
new WeakMap(o5, 26, o11);
__probe("step", o11, arr8, arr7, arr6, o5, big3);
// [date_from_parts]
const f13 = Date;
let n14 = 99;
var n15 = 5;
const n16 = 1;
var n19 = 59;
var o20 = new f13(n14, n15, n16, 999, 1000, n19);
const o21 = o20;
// [date_fields]
const n22 = o21.getUTCDay();
const n23 = n22;
__probe("step", n23, n22, o21, o20, n19, n16);
// [int_array]
var arr24 = [-4, 1, -7, 3, 1, 9007199254740991, 255, 255];
__probe("step", arr24, n23, n22, o21, o20, n19);
function f25(p26, {message: {c: p27} = arr24} = arr6) {
    const arr28 = p26.toReversed();
    const o30 = new WeakSet();
    return Array;
}
for (let i32 = 0; i32 < 10; i32++) {
    const f34 = f25(arr24);
}
__probe("warm", f25, arr24, n23, n22, o21, o20);
// [callback_property]
arr6.valueOf = WeakMap;
__probe("step", f25, arr24, n23, n22, o21, o20);
// [trivial_function]
var f35 = function () {
    return f25;
};
__probe("step", f35, f25, arr24, n23, n22, o21);
// [constructor_call]
const o36 = new f25(arr6);
__probe("step", o36, f35, f25, arr24, n23, n22);
// [super_property_update]
var o40 = {
    __proto__: o5,
    m() {
        super.__proto__ ??= n23;
    },
};
o40["m"]();
__probe("step", o40, o36, f35, f25, arr24, n23);
const f43 = f25(arr8, o40);
__probe("changed", f43, o40, o36, f35, f25, arr24);
