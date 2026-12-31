// [builtin_object_instance]
var n0 = 8;
const f1 = Array;
let arr2 = new f1(n0);
// [bigint]
const big3 = 10n;
// [builtin_object_instance]
let f4 = WeakMap;
new f4();
// [typed_array]
var n7 = 37;
const o8 = new Float32Array(n7);
__probe("step", o8, n7, f4, big3, arr2, f1);
// [super_in_object_literal]
var o14 = {
    a: 2,
    get g() {
        const n11 = this.a;
        return n11 * 2;
    },
};
let n15 = 2.0;
var o16 = { a: n15 };
var o20 = {
    __proto__: o14,
    m(p18) {
        let v19 = super.a;
        return v19;
    },
};
const o21 = o20;
var o26 = {
    toString() {
        Object.setPrototypeOf(o21, o16);
        return "a";
    },
};
var s27 = "m";
var v28 = o21[s27](o26);
const v29 = v28;
let v30 = o21.a;
var n31 = o14.a;
var n32 = o16.a;
const arr34 = [v30, n31, n32];
__probe("step", arr34, n32, n31, v30, v29, v28);
// [computed_property_assignment]
o16[2] = n32;
__probe("step", arr34, n32, n31, v30, v29, v28);
function f35(p36, p37) {
    var b38 = f4 instanceof p37;
    var f39 = function () {
        return 2;
    };
    var o42 = {
        __proto__: o14,
        m() {
            super.hasOwnProperty(arr34, v28);
        },
    };
    n0 * o42["m"]();
    p37 >>= v30;
    +big3;
    return p37;
}
for (let i48 = 0; i48 < 10; i48++) {
    var v50 = f35(2, f35);
}
__probe("warm", f35, arr34, n32, n31, v30, v29);
// [array]
let arr51 = [n7, o16, f35];
__probe("step", arr51, f35, arr34, n32, n31, v30);
// [super_property_update]
var o53 = {
    __proto__: o26,
    m() {
        super.y <<= n31;
    },
};
var s54 = "m";
var v55 = o53[s54]();
__probe("step", v55, s54, o53, arr51, f35, arr34);
// [throw]
throw n32;
__probe("step", v55, s54, o53, arr51, f35, arr34);
// [constructor_call]
new f1();
__probe("step", v55, s54, o53, arr51, f35, arr34);
const v57 = f35(2, f4);
__probe("changed", v57, v55, s54, o53, arr51, f35);
