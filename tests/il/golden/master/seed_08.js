// [undefined]
let v0 = undefined;
// [builtin_object_instance]
const n1 = 16;
var arr3 = new Array(n1);
let o5 = new Set();
// [string]
let s7 = "򄵵ÅMþ";
// [boolean]
const b8 = true;
// [conditional_throw]
if (!b8) {
    throw Set;
}
__probe("step", b8, s7, o5, arr3, n1, v0);
// [property_assignment]
var b10 = delete o5[arr3];
arr3.n = n1;
__probe("step", b10, b8, s7, o5, arr3, n1);
// [builtin_object_instance]
const f11 = Date;
const o12 = new f11();
function f13(p14, p15 = s7, {e: {toJSON: p16, __proto__: p17, c: {f: p18, y: p19} = arr3} = o12, ...p20} = o12, p21) {
    var f22 = function () {
        return arr3;
    };
    return p14;
}
function f23({prototype: p24, [Set]: {valueOf: {42: p25, 0: p26, [s7]: p27} = arr3, ...p28} = o12, e: {toJSON: p29} = o12} = o5, p30) {
    var v31 = p25[42];
    return v0;
}
for (let i32 = 0; i32 < 100; i32++) {
    f13(arr3, "-0", arr3, f13);
}
for (let i35 = 0; i35 < 10; i35++) {
    f23(o5, i35);
}
__probe("warm", f23, f13, o12, f11, b10, b8);
const v38 = f23(o5, n1);
let arr40 = f13([b8, v38, f23, f11, b10], s7, arr3, f23);
__probe("end", arr40, v38, f23, f13, o12, f11);
