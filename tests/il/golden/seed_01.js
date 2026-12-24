// [array]
Symbol("length");
var arr3 = [];
// [integer]
const n4 = 9007199254740991;
// [builtin_object_instance]
const f5 = Date;
var o6 = new f5();
__probe("step", o6, f5, n4, arr3);
// [unary]
let n8 = 934;
var n9 = n8--;
__probe("step", n9, n8, o6, f5, n4, arr3);
// [regexp_tree]
var o12 = /a/g;
// [regexp_constructor]
var o14 = new RegExp(o12, "");
__probe("step", o14, o12, n9, n8, o6, f5);
function f15(p16, p17, p18, p19 = f5) {
    let v20 = n4 + p16;
    let n21 = o14 >> o14;
    const o22 = arguments;
    var o23 = { value: "" };
    var o24 = Reflect;
    var b26 = o24.defineProperty(o22, "3", o23);
    var b27 = b26;
    var v28 = o22[3];
    var v29 = v28;
    arr3.values();
    const n31 = 0x40;
    var o32 = Math;
    var n34 = 4294967294;
    var n35 = o32.abs(1024);
    var n36 = o32.max(o12, 1024);
    f5(o12, o22);
    return n8;
    return "3";
}
for (let i38 = 0; i38 < 10; i38++) {
    f15(arr3, f15, arr3);
}
__probe("warm", f15, o14, o12, n9, n8, o6);
// [update]
f15 += f15;
__probe("step", f15, o14, o12, n9, n8, o6);
// [java_numeric_pipeline]
o6.__proto__;
var f43 = function (p44, p45) {
    const n46 = p44 + p45;
    var n47 = n46;
    var s48 = J.typeOf(n47);
    var s49 = s48;
    let n50 = n47 + p44;
    let n51 = 0;
    let n52 = n50 | n51;
    n47 = n52;
    var s54 = J.typeOf(n47);
    n47++;
    const s56 = J.typeOf(n47);
    const v57 = J.echo(n47);
    const s58 = J.over(n47);
    return [s49, s54, s56, v57, s58];
};
let n61 = NaN;
var arr62 = f43(NaN, n61);
var arr63 = arr62;
const n64 = 3;
var arr66 = f43(n64, 3);
var arr67 = arr66;
var arr70 = f43(0.1, arr62);
__probe("step", arr70, arr67, arr66, n64, arr63, arr62);
// [unbound_function_call]
const f71 = RegExp.bind(o14);
__probe("step", f71, arr70, arr67, arr66, n64, arr63);
// [object_hierarchy]
var o72 = {};
var o73 = {};
var o74 = {};
var o75 = {};
o72.foo = f71;
o73.foo = n9;
o73.m = n8;
o74.foo = n9;
o74.m = 3;
o74.x = arr62;
o75.foo = o72;
o75.m = o74;
o75.c = arr3;
__probe("step", o75, o74, o73, o72, f71, arr70);
// [arrow_function]
var f76 = (p77, p78, p79, p80) => {
    return arr67;
};
__probe("step", f76, o75, o74, o73, o72, f71);
// [negative_number]
var n82 = 0o4;
-n82;
__probe("step", n82, f76, o75, o74, o73, o72);
