// [builtin_object_instance]
var n0 = 8;
new Array(n0);
// [bigint]
const big3 = 10n;
// [builtin_object_instance]
const f4 = WeakMap;
var o5 = new f4();
// [typed_array]
let n7 = 37;
const o8 = new Float64Array(n7);
__probe("step", o8, n7, o5, f4, big3, n0);
// [super_in_object_literal]
var o14 = {
    a: 2,
    get g() {
        var n11 = this.a;
        return n11 * 2;
    },
};
let n15 = 2.0;
var o16 = { a: n15 };
var o20 = {
    __proto__: o14,
    m(p18) {
        return super.a;
    },
};
const o21 = o20;
var o26 = {
    toString() {
        let f23 = Object;
        f23.setPrototypeOf(o21, o16);
        return "a";
    },
};
var v28 = o21["m"](o26);
const v29 = v28;
var v30 = o21.a;
const n31 = o14.a;
let n32 = o16.a;
var arr33 = [v30, n31, n32];
const arr34 = arr33;
__probe("step", arr34, arr33, n32, n31, v30, v29);
// [computed_property_assignment]
o16[2] = n32;
__probe("step", arr34, arr33, n32, n31, v30, v29);
function f35(p36, p37) {
    f4 instanceof p37;
    var f39 = function () {
        return 2;
    };
    var o42 = {
        __proto__: o14,
        m() {
            super.hasOwnProperty(arr34, v28);
        },
    };
    var s43 = "m";
    const v45 = n0 * o42[s43]();
    p37 >>= v30;
    const n46 = +big3;
    return v45;
    const b49 = Reflect.has(o42, "0");
    const b50 = b49;
    return n46;
}
for (let i51 = 0; i51 < 10; i51++) {
    const v53 = f35(i51, f4);
}
__probe("warm", f35, arr34, arr33, n32, n31, v30);
// [number_computation]
const n55 = 3221225471;
const n56 = 0.0;
var n57 = n7 >> n56;
var n58 = n56 << n7;
-(n58 ?? n58);
const n61 = Math.floor(n57);
__probe("step", n61, n58, n57, n56, n55, f35);
// [data_view]
var o64 = new ArrayBuffer(24);
const o65 = o64;
let n66 = 1;
var o68 = new DataView(o65, n66);
const o69 = o68;
let n70 = 1;
try {
    let v71 = o69.setUint32(n70, n70);
    const v72 = v71;
} catch (e73) {
    __probe("catch", e73, n70, o69, o68, n66, o65);
}
try {
    let v75 = o69.setInt8(15, n61);
    const v76 = v75;
} catch (e77) {
    __probe("catch", e77, n70, o69, o68, n66, o65);
}
__probe("step", n70, o69, o68, n66, o65, o64);
// [property_assignment]
o65.a = big3;
__probe("step", n70, o69, o68, n66, o65, o64);
// [update]
f35 >>= v28;
__probe("step", n70, o69, o68, n66, o65, o64);
// [super_property_increment]
var o80 = {
    __proto__: o5,
    m() {
        --super.a;
    },
};
let s81 = "m";
o80[s81]();
__probe("step", s81, o80, n70, o69, o68, n66);
