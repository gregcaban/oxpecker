// [builtin_object_instance]
var arr2 = new Array(8);
// [bigint]
var big3 = 10n;
// [builtin_object_instance]
var f4 = WeakMap;
const o5 = new f4();
// [typed_array]
let f6 = Float64Array;
const n7 = 37;
let o8 = new f6(n7);
__probe("step", o8, n7, f6, o5, f4, big3);
// [property_site_shape_change]
var o11 = { x: 2 };
var f12 = function (p13) {
    var v14 = p13.x;
    const n15 = 1;
    return v14 + n15;
};
const arr17 = [];
const arr18 = arr17;
for (let i19 = 0; i19 < 3; i19++) {
    let n22 = arr18.push(f12(o11));
}
let arr23 = [2];
o11 = arr23;
var v24 = f12(o11);
var n25 = arr18.push(v24);
__probe("step", n25, v24, arr23, arr18, arr17, f12);
// [element_assignment]
o5[1] = 2;
__probe("step", n25, v24, arr23, arr18, arr17, f12);
function f26(p27, p28) {
    o5.valueOf = f6;
    arr18.length = f6;
    o11.__proto__;
    var n31 = 4294967296;
    var b33 = !big3;
    let n34 = -1000.0;
    !Math.min(p27, big3);
    !n34;
    const b38 = !b33;
    return n31;
}
for (let i39 = 0; i39 < 10; i39++) {
    var n41 = f26(n7, f26);
}
__probe("warm", f26, n25, v24, arr23, arr18, arr17);
// [super_property_update]
[o5, 2, f26];
var o44 = {
    __proto__: arr18,
    m() {
        super.y <<= n25;
    },
};
var v46 = o44["m"]();
__probe("step", o44, f26, n25, v24, arr23, arr18);
// [switch]
switch (n25) {
    default:
        break;
}
__probe("step", v46, o44, f26, n25, v24, arr23);
f26(8, v46);
