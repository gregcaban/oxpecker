// [builtin_object_instance]
let f1 = Array;
var arr2 = new f1(8);
var f4 = WeakMap;
new f4();
// [typed_array]
const f6 = Float64Array;
var n7 = 37;
new f6(n7);
__probe("step", n7, f6, f4, arr2, f1);
// [numeric_local_type_flip]
var f9 = function (p10, p11) {
    let n12 = 0;
    let v13 = n12;
    var n14 = v13 / v13;
    v13 = n14;
    v13 = p11 >>> 0;
    let n18 = p10 | 0;
    v13 = n18;
    v13 = 10n;
    v13 = v13 + p11;
    return [v13];
};
var arr21 = [];
const arr22 = arr21;
const n23 = 10;
const n24 = 10;
try {
    var n26 = arr22.push(f9(n23, n24));
} catch (e27) {
    var n29 = arr22.push(e27.name);
}
const n31 = 2.2250738585072014e-308;
try {
    arr22.push(f9(3.0, n31));
} catch (e34) {
    arr22.push(e34.name);
}
try {
    const arr38 = f9(f9, 1);
    arr22.push(arr38);
} catch (e40) {
    let v41 = e40.name;
    const n42 = arr22.push(v41);
}
__probe("step", n31, n24, n23, arr22, arr21, f9);
function f44(p45, p46, p47, p48) {
    var o51 = {
        __proto__: p48,
        m() {
            super.__proto__;
        },
    };
    var v53 = o51["m"]();
    p46 = v53;
    f9 = v53;
    return "m";
    var f54 = Promise;
    var o56 = f54.race([]);
    var f57 = function (p58) {
        __probe("step", p58, f57, o56, f54, v53, o51);
        var o60 = Promise.reject(p58);
        return o60;
    };
    var f61 = function (p62) {
        __probe("step", p62, f61, f57, o56, f54, v53);
        return p62;
    };
    var o64 = o56.then(f57, f61);
    let b65 = arr2 < p46;
    let o66 = arguments;
    const n68 = 43;
    var o69 = new Uint8Array(n68);
    return p47;
}
for (let i70 = 0; i70 < 10; i70++) {
    var s72 = f44(arr21, f1, f9, f9);
}
__probe("warm", f44, n31, n24, n23, arr22, arr21);
// [regexp_tree]
const o73 = /a/;
// [string_split]
let arr76 = ("aa-").split(o73, 2);
var arr77 = arr76;
__probe("step", arr77, arr76, o73, f44, n31, n24);
// [typed_array]
const f78 = BigUint64Array;
var n79 = 44;
var o80 = new f78(n79);
__probe("step", o80, n79, f78, arr77, arr76, o73);
// [string]
var o81 = {};
let s82 = "ÿ\u000c";
__probe("step", s82, o81, o80, n79, f78, arr77);
// [integer]
let n83 = 0xbb5;
__probe("step", n83, s82, o81, o80, n79, f78);
// [update]
f44 **= f44;
__probe("step", n83, s82, o81, o80, n79, f78);
// [element_assignment]
o81[6] = n79;
__probe("step", n83, s82, o81, o80, n79, f78);
