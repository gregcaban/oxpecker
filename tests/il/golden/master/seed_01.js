// [symbol]
const s1 = "length";
// [array]
Symbol(s1);
const arr3 = [];
// [integer]
let n4 = 9007199254740991;
// [builtin_object_instance]
var f5 = Date;
var o6 = new f5();
// [integer]
var n7 = 934;
__probe("step", n7, o6, f5, n4, arr3, s1);
// [unary]
let n8 = n7;
var n9 = n8--;
__probe("step", n8, n7, o6, f5, n4, arr3);
// [special_number]
let n10 = Infinity;
__probe("step", n10, n9, n8, n7, o6, f5);
// [regexp_tree]
let o12 = /a/g;
// [regexp_constructor]
let o14 = new RegExp(o12, "");
__probe("step", o14, o12, n10, n9, n8, n7);
function f15(p16, p17, p18, p19 = f5) {
    let v20 = n4 + p16;
    new Uint32Array(17);
    Symbol.bind(o6, o14, Uint32Array);
    return f5;
}
for (let i25 = 0; i25 < 100; i25++) {
    f15(arr3, RegExp, arr3, n9);
}
__probe("warm", f15, o14, o12, n10, n9, n8);
// [number_computation]
var n30 = 7 | 7;
const n31 = Math.max(n30, n30);
__probe("step", n31, n30, f15, o14, o12, n10);
// [element_retrieval]
var v32 = o14[3];
__probe("step", v32, n31, n30, f15, o14, o12);
// [callsite_relink]
var f33 = function (p34, p35) {
    return p34 | p35;
};
let arr37 = [];
let arr38 = arr37;
for (let i39 = 0; i39 < 5; i39++) {
    const v41 = f33(o14, i39);
    var n42 = arr38.push(v41);
}
const v44 = f33(v32, 255);
arr38.push(v44);
let v46 = f33(o14, v32);
arr38.push(v46);
__probe("step", v46, v44, arr38, arr37, f33, v32);
// [try_catch]
try {
} catch (e48) {
    var o51 = { x: 1000 };
    var f52 = function (p53) {
        return p53.x + 1;
    };
    let arr57 = [];
    let arr58 = arr57;
    for (let i59 = 0; i59 < 3; i59++) {
        var v61 = f52(o51);
        arr58.push(v61);
    }
    var o63 = { x: s1 };
    let f64 = Object;
    f64.setPrototypeOf(o51, o63);
    var b66 = delete o51.x;
    const v67 = f52(o51);
    const n68 = arr58.push(v67);
    let s70 = typeof e48;
}
__probe("step", v46, v44, arr38, arr37, f33, v32);
// [binary]
const n71 = n4 >> n30;
__probe("step", n71, v46, v44, arr38, arr37, f33);
// [eval]
var s72 = "arr3[v32];\n";
var v75 = eval(s72);
__probe("step", v75, s72, n71, v46, v44, arr38);
const f76 = f15(v32, f33, arr3, o12);
__probe("changed", f76, v75, s72, n71, v46, v44);
