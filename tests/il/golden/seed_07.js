// [array]
var arr2 = [1000000000.0];
const arr3 = [arr2, arr2];
// [builtin_function]
let f4 = Number;
__probe("step", f4, arr3, arr2);
// [type_test]
let s6 = typeof 256;
const s7 = "symbol";
var b8 = s6 === s7;
__probe("step", b8, s7, s6, f4, arr3, arr2);
// [prototype_overwrite]
var o10 = new Object();
var o12 = Object.setPrototypeOf(arr2, o10);
__probe("step", o10, b8, s7, s6, f4, arr3);
// [integer]
const n13 = 0o1363;
__probe("step", n13, o12, o10, b8, s7, s6);
// [builtin_object_instance]
var f14 = WeakSet;
var o15 = new f14();
__probe("step", o15, f14, n13, o12, o10, b8);
// [property_site_shape_change]
const n16 = 10;
let o18 = { y: n16 };
var f19 = function (p20) {
    const v21 = p20.y;
    let n22 = 1;
    return v21 + n22;
};
var arr25 = [];
for (let i26 = 0; i26 < 3; i26++) {
    var n29 = arr25.push(f19(o18));
}
o18 = [1000];
arr25.push(f19(o18));
__probe("step", arr25, f19, o18, n16, o15, f14);
// [java_numeric_pipeline]
const o33 = J;
var f34 = function (p35, p36) {
    var n38 = p35 + p36;
    var s39 = o33.typeOf(n38);
    const s40 = s39;
    n38 = n38 - p35;
    const s42 = o33.typeOf(n38);
    const s43 = s42;
    var n44 = n38++;
    var s45 = o33.typeOf(n38);
    return [s40, s43, s45, o33.echo(n38), o33.over(n38)];
};
let n50 = NaN;
const arr52 = f34(127, n50);
let n53 = 2;
var n54 = 2;
const arr56 = f34(n53, n54);
var n57 = 1.5;
let arr58 = f34(n57, Object);
const arr59 = arr58;
__probe("step", arr59, arr58, n57, arr56, n54, n53);
// [string]
var s60 = "";
__probe("step", s60, arr59, arr58, n57, arr56, n54);
function f61(p62, p63, p64, p65) {
    127 | s6;
    return arr59;
}
function f68(p69 = n16, ...p70) {
    let o71 = /^a/s;
    var o74 = {
        __proto__: o12,
        m() {
            var v73 = super.hasOwnProperty();
        },
    };
    var s75 = "m";
    let v76 = o74[s75]();
    const n77 = 0o12;
    return o33;
}
for (let i78 = 0; i78 < 100; i78++) {
    f61(1000000000.0, n54, s60, s6);
}
for (let i81 = 0; i81 < 100; i81++) {
    var o83 = f68(n16, n16, n13, 127);
}
__probe("warm", f68, f61, s60, arr59, arr58, n57);
var o84 = f68();
var arr85 = f61(n50, 1000000000.0, s7, s6);
__probe("end", arr85, o84, f68, f61, s60, arr59);
