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
Object.setPrototypeOf(arr2, o10);
__probe("step", o10, b8, s7, s6, f4, arr3);
// [integer]
const n13 = 0o1363;
__probe("step", n13, o10, b8, s7, s6, f4);
// [builtin_object_instance]
var f14 = WeakSet;
var o15 = new f14();
__probe("step", o15, f14, n13, o10, b8, s7);
// [numeric_local_type_flip]
var f16 = function (p17, p18) {
    const n19 = 1000;
    let v20 = n19;
    const n21 = 1000;
    var v22 = n21;
    v20 += v20;
    v20 = Math.imul(v22, p17);
    v20 = 3197n;
    v22 = v20 + v20;
    var arr27 = [v20, v22];
    return arr27;
};
var arr28 = [];
var arr29 = arr28;
const n31 = 256;
try {
    arr29.push(f16(1000, n31));
} catch (e34) {
    var v35 = e34.name;
    const n36 = arr29.push(v35);
}
const n38 = 2.2250738585072014e-308;
try {
    var arr39 = f16(1.7976931348623157e+308, n38);
    var n40 = arr29.push(arr39);
} catch (e41) {
    var v42 = e41.name;
    arr29.push(v42);
}
try {
    arr29.push(f16(arr29, 255));
} catch (e47) {
    let v48 = e47.name;
    arr29.push(v48);
}
__probe("step", n38, n31, arr29, arr28, f16, o15);
// [typed_array]
let n51 = 3;
var o52 = new Uint16Array(n51);
__probe("step", o52, n51, n38, n31, arr29, arr28);
function f54(p55, p56, p57, p58) {
    var s59 = p56.toWellFormed();
    let s60 = s59;
    return o10;
}
function f61(p62, p63 = Object) {
    let f64 = Uint16Array;
    var o66 = new f64(1);
    o15.__proto__;
    return 256;
}
for (let i68 = 0; i68 < 10; i68++) {
    f54(s7, s7, arr2, f16);
}
for (let i71 = 0; i71 < 100; i71++) {
    let n73 = f61(f61, Object);
}
__probe("warm", f61, f54, o52, n51, n38, n31);
var n74 = f61(f16);
var o75 = f54(s7, "è\\å\u001e򯬟", arr28, b8);
__probe("end", o75, n74, f61, f54, o52, n51);
