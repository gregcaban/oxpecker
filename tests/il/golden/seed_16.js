// [builtin_object_instance]
var f1 = WeakMap;
let o2 = new f1();
// [boolean]
let b3 = true;
// [typed_array_from]
let v6 = Float64Array["from"](o2, f1);
var v7 = v6;
__probe("step", v7, v6, b3, o2, f1);
// [typed_array]
Float64Array.bind(o2);
let o11 = new Int16Array(29);
__probe("step", o11, v7, v6, b3, o2, f1);
function f13(p14, p15, p16 = "from") {
    o2.m &&= p14;
    return p16;
}
function f18(p19, p20) {
    var b23 = delete arguments[0];
    var v24 = arguments[0];
    var v25 = v24;
    return 0xbfffffff;
}
for (let i27 = 0; i27 < 10; i27++) {
    var s29 = f13(v7, "from");
}
for (let i30 = 0; i30 < 10; i30++) {
    f18(o2, o11);
}
__probe("warm", f18, f13, o11, v7, v6, b3);
const n33 = f18(v6, o11);
f13(0xbfffffff, "from");
__probe("end", n33, f18, f13, o11, v7, v6);
