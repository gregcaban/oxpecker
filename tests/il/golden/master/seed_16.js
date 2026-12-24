// [bigint]
let big0 = 255n;
// [builtin_object_instance]
let f1 = WeakMap;
var o2 = new f1();
// [typed_array_from]
let s5 = "from";
var v7 = Float32Array[s5](o2, f1);
__probe("step", v7, s5, o2, f1, big0);
// [typed_array]
Float32Array.bind(o2);
let n10 = 29;
var o11 = new Int16Array(n10);
__probe("step", o11, n10, v7, s5, o2, f1);
function f13(p14, p15, p16 = s5) {
    o2.m &&= p14;
    return p16;
}
function f18(p19, p20) {
    var v21 = new.target;
    const o23 = new WeakSet();
    var n25 = 53;
    new Float32Array(n25);
    return WeakSet;
}
for (let i27 = 0; i27 < 10; i27++) {
    const s29 = f13(0xbfffffff, s5);
}
for (let i30 = 0; i30 < 100; i30++) {
    let f32 = f18(o11, o11);
}
__probe("warm", f18, f13, o11, n10, v7, s5);
f18(o2, o11);
var s34 = f13(n10, s5);
__probe("end", s34, f18, f13, o11, n10, v7);
