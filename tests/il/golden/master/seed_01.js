// [symbol]
const f0 = Symbol;
let v2 = f0("length");
// [array]
var arr3 = [];
// [builtin_object_instance]
var o6 = new Date();
__probe("step", o6, arr3, v2, f0);
// [unary]
let n8 = 934;
let n9 = n8--;
__probe("step", n9, n8, o6, arr3, v2, f0);
// [regexp_constructor]
var f11 = RegExp;
// [regexp_tree]
var o12 = /a/g;
// [regexp_constructor]
let s13 = "";
var o14 = new f11(o12, s13);
__probe("step", o14, s13, o12, f11, n9, n8);
function f15(p16, p17, p18, p19 = Date) {
    var v20 = 9007199254740991 + p16;
    const f21 = Uint32Array;
    const n22 = 17;
    new f21(n22);
    let f24 = f0.bind(o6, o14, f21);
    return Date;
}
for (let i25 = 0; i25 < 100; i25++) {
    const f27 = f15(arr3, f11, arr3, n9);
}
__probe("warm", f15, o14, s13, o12, f11, n9);
// [number_computation]
var n30 = 7 | 7;
const n31 = Math.max(n30, n30);
__probe("step", n31, n30, f15, o14, s13, o12);
// [activation_pair]
var v32 = o14[3];
var f33 = function (p34, p35) {
    const n36 = 256;
    let n37 = n36;
    var n39 = 256;
    n39 = -p35;
    n39 = ~p34;
    n37 += p34;
    var n42 = ~n37;
    n39 = n42;
    return n37 + n39;
};
var f44 = function (p45, p46) {
    let v49 = arguments[0];
    const n50 = 256;
    let n51 = n50;
    var n53 = 256;
    const n54 = -p46;
    n53 = n54;
    n53 = ~p45;
    n51 += p45;
    n53 = ~n51;
    return n51 + n53;
};
var n59 = f33(7, n8);
var n60 = f44(7, n8);
let arr61 = [n59, n60];
let arr62 = arr61;
__probe("step", arr62, arr61, n60, n59, f44, f33);
// [integer]
const n63 = 0o12153;
__probe("step", n63, arr62, arr61, n60, n59, f44);
// [binary]
var n64 = 9007199254740991 >> n30;
__probe("step", n64, n63, arr62, arr61, n60, n59);
// [do_while_loop]
let n66 = 0;
do {
    const v68 = f33.call(o12, n66, 7);
    v32[9] /= 7;
    var n69 = n66++;
} while (n66 < 5);
__probe("step", n66, n64, n63, arr62, arr61, n60);
// [constructor_call]
const o72 = new Date(f44, n31);
__probe("step", o72, n66, n64, n63, arr62, arr61);
// [special_number]
var n73 = Infinity;
-n73;
__probe("step", n73, o72, n66, n64, n63, arr62);
var f75 = f15(arr62, Date, arr61);
__probe("changed", f75, n73, o72, n66, n64, n63);
