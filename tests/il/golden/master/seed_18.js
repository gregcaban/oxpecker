// [builtin_object_instance]
var n0 = 8;
const f1 = Array;
let arr2 = new f1(n0);
const o5 = new WeakMap();
__probe("step", o5, arr2, f1, n0);
// [trivial_function]
var f7 = function () {
    return n0;
};
__probe("step", f7, o5, arr2, f1, n0);
// [binary]
var v8 = n0 || arr2;
var n9 = WeakMap ^ f7;
__probe("step", n9, v8, f7, o5, arr2, f1);
// [reassignment]
f7 = WeakMap;
__probe("step", n9, v8, f7, o5, arr2, f1);
// [array]
var arr10 = [WeakMap, 10n];
// [for_of_pattern_loop]
var arr11 = [arr10];
// [builtin_object_instance]
var o13 = new WeakMap();
// [for_of_pattern_loop]
for (var [i14 = arr10, {prototype: i15, 1: i16, [o5]: i17} = o13, i18] of arr11) {
}
__probe("step", o13, arr11, arr10, n9, v8, f7);
// [element_retrieval]
let v20 = arr10[9];
__probe("step", v20, o13, arr11, arr10, n9, v8);
function f21(p22, p23, p24, p25) {
    const v26 = new.target;
    p23.length &&= n0;
    var o31 = {
        then(p29, p30) {
            __probe("step", p30, p29, v26, p25, p24, p23);
            throw n9;
        },
    };
    var o33 = Promise.resolve(o31);
    var f34 = function (p35) {
        __probe("step", p35, f34, o33, o31, v26, p25);
        throw arr11;
    };
    var f36 = function (p37) {
        __probe("step", p37, f36, f34, o33, o31, v26);
    };
    var o39 = o33.then(f34, f36);
    f34 << 63321;
    f36 %= f36;
    const v42 = arr2[9];
    return arr10;
}
for (let i43 = 0; i43 < 100; i43++) {
    let arr45 = f21(arr11, arr2, i43, arr2);
}
__probe("warm", f21, v20, o13, arr11, arr10, n9);
// [super_property_update]
var o47 = {
    __proto__: arr11,
    m() {
        super.c /= n9;
    },
};
const s48 = "m";
var v49 = o47[s48]();
__probe("step", s48, o47, f21, v20, o13, arr11);
// [number_computation]
f21 << WeakMap;
var o51 = Math;
let n52 = 128;
const n53 = 2;
let n55 = o51.floor(n52);
const n56 = o51.trunc(n52);
__probe("step", n56, n55, n53, n52, o51, v49);
// [negative_number]
var n58 = -65536;
__probe("step", n58, n56, n55, n53, n52, o51);
f21(arr10, v8, n55, v49);
