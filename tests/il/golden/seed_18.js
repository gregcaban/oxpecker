// [builtin_object_instance]
let n0 = 8;
var arr2 = new Array(n0);
// [bigint]
let big3 = 10n;
// [builtin_object_instance]
var o5 = new WeakMap();
// [typed_array]
const o8 = new Float64Array(37);
__probe("step", o8, o5, big3, arr2, n0);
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
// [bigint]
let big43 = 3471n;
__probe("step", big43, n37, n31, n30, arr22, arr21);
function f44(p45, p46, p47, p48) {
    var o51 = {
        __proto__: p48,
        m() {
            super.__proto__;
        },
    };
    var s52 = "m";
    var v53 = o51[s52]();
    function f54(p55, p56 = p45, p57) {
        return 37;
    }
    let n58 = f54(arr21, p45, WeakMap);
    let n59 = f54 << arr21;
    var f60 = function* (p61, ...p62) {
        const f63 = WeakSet;
        new f63();
        arr2.valueOf = Array;
        let arr65 = [p47, n31];
        yield* arr65;
        return 37;
    };
    let o66 = f60(f9, v53);
    return v53;
}
for (let i67 = 0; i67 < 100; i67++) {
    f44(arr21, WeakMap, n30, arr22);
}
__probe("warm", f44, big43, n37, n31, n30, arr22);
// [super_property_update]
var o71 = {
    __proto__: o5,
    m() {
        super[2] >>>= n30;
    },
};
let s72 = "m";
o71[s72]();
__probe("step", s72, o71, f44, big43, n37, n31);
// [int_array]
var arr74 = [16, 6, -4];
__probe("step", arr74, s72, o71, f44, big43, n37);
// [integer]
const n75 = 0b11100010;
__probe("step", n75, arr74, s72, o71, f44, big43);
let v76 = f44(arr22, Array, arr21, arr74);
__probe("changed", v76, n75, arr74, s72, o71, f44);
