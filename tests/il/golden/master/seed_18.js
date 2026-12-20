// [builtin_object_instance]
let n0 = 8;
var arr2 = new Array(n0);
// [bigint]
let big3 = 10n;
// [builtin_object_instance]
new WeakMap();
// [typed_array]
const o8 = new Float32Array(37);
__probe("step", o8, big3, arr2, n0);
// [numeric_local_type_flip]
var f9 = function (p10, p11) {
    let v13 = 0;
    let n14 = v13 / v13;
    v13 = n14;
    var n15 = 0;
    const n16 = p11 >>> n15;
    v13 = n16;
    v13 = p10 | 0;
    v13 = big3;
    var v19 = v13 + p11;
    v13 = v19;
    return [v13];
};
const arr21 = [];
const arr22 = arr21;
try {
    const arr25 = f9(10, 10);
    arr22.push(arr25);
} catch (e27) {
    const v28 = e27.name;
    arr22.push(v28);
}
const n30 = 3.0;
const n31 = 2.2250738585072014e-308;
try {
    arr22.push(f9(n30, n31));
} catch (e34) {
    arr22.push(e34.name);
}
const n37 = 1;
try {
    arr22.push(f9(f9, n37));
} catch (e40) {
    arr22.push(e40.name);
}
__probe("step", n37, n31, n30, arr22, arr21, f9);
// [array]
let arr43 = [Array, big3, n0, Array, 10];
__probe("step", arr43, n37, n31, n30, arr22, arr21);
// [prototype_overwrite]
arr21.__proto__ = arr22;
__probe("step", arr43, n37, n31, n30, arr22, arr21);
// [builtin_function]
var v44 = arr43[Float32Array];
var f45 = isNaN;
__probe("step", f45, v44, arr43, n37, n31, n30);
// [reassignment]
f9 = f45;
__probe("step", f45, v44, arr43, n37, n31, n30);
function f46(p47, p48, p49, p50) {
    let o52 = Promise.resolve(p48);
    const o53 = o52;
    const f54 = Promise;
    var o55 = f54.resolve(v44);
    var f56 = function (p57) {
        __probe("step", p57, f56, o55, f54, o53, o52);
        let f58 = Promise;
        let o59 = f58.reject(p57);
        return o59;
    };
    var o60 = o53.finally(f56);
    var f61 = function (p62) {
        __probe("step", p62, f61, o60, f56, o55, f54);
        return n31;
    };
    let o63 = o55.then(f61);
    var f64 = function (p65) {
        __probe("step", p65, f64, o63, f61, o60, f56);
    };
    var o66 = o60.catch(f64);
    var f67 = function (p68) {
        __probe("step", p68, f67, o66, f64, o63, f61);
    };
    var o69 = o63.then(f67);
    var f70 = function (p71) {
        __probe("step", p71, f70, o69, f67, o66, f64);
        return p71;
    };
    const o72 = o66.finally(f70);
    var f73 = function (p74) {
        __probe("step", p74, f73, o72, f70, o69, f67);
        return p74;
    };
    let o75 = o69.then(f73);
    var o76 = o75;
    var o77 = o72;
    const arr78 = [1000.0, 1.7976931348623157e+308, 0.1, 5e-324, 0.5, 1.7976931348623157e+308];
    return o69;
}
for (let i79 = 0; i79 < 100; i79++) {
    f46(n30, 37, arr2, Array);
}
__probe("warm", f46, f45, v44, arr43, n37, n31);
arr22["fill"](10);
f9 = 10;
__probe("step", f46, f45, v44, arr43, n37, n31);
// [integer]
var n85 = 0b110111101;
__probe("step", n85, f46, f45, v44, arr43, n37);
// [super_property_update]
var o87 = {
    __proto__: arr2,
    m() {
        super.__proto__ ??= 63321;
    },
};
o87["m"]();
__probe("step", o87, n85, f46, f45, v44, arr43);
let o90 = f46(n30, big3, 10, f46);
__probe("changed", o90, o87, n85, f46, f45, v44);
