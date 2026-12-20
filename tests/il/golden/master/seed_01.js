// [symbol]
var f0 = Symbol;
const v2 = f0("length");
// [array]
var arr3 = [];
// [builtin_object_instance]
var o6 = new Date();
__probe("step", o6, arr3, v2, f0);
// [unary]
let n8 = 934;
let n9 = n8--;
__probe("step", n9, n8, o6, arr3, v2, f0);
// [special_number]
let n10 = Infinity;
__probe("step", n10, n9, n8, o6, arr3, v2);
// [reflect_call]
let s12 = "b";
var arr13 = Reflect.ownKeys(arr3);
let arr14 = arr13;
__probe("step", arr14, arr13, s12, n10, n9, n8);
function f15(p16, p17, p18, p19) {
    arr14 = arr13;
    Reflect.__proto__ = arr14;
    let n21 = 37;
    new BigUint64Array(n21);
    const f23 = Float16Array;
    const v25 = f23["from"]("length");
    var v26 = v25;
    var f27 = function (p28) {
        var n29 = 0o20000000000;
        var n30 = n29;
        var n31 = n30++;
        let n32 = 0;
        var n33 = n30 | n32;
        var n35 = n30 >>> 0;
        let n37 = n30 | 0;
        const b38 = n30 === n37;
        let arr39 = [n30, n33, n35, b38];
        return arr39;
    };
    let arr45 = f27(0.5);
    v26 = 9007199254740991;
    n10 >> arr45;
    arr45[4];
    return 2147483647;
}
for (let i48 = 0; i48 < 10; i48++) {
    let n50 = f15(n9, Date, n9, f15);
}
__probe("warm", f15, arr14, arr13, s12, n10, n9);
// [api_function_call]
let n51 = f15(n10, f15, n10, f0);
__probe("step", n51, f15, arr14, arr13, s12, n10);
// [function_with_arguments_access]
var o52 = { g: Reflect, ...arr13, ...arr13 };
var f53 = function (p54, p55) {
    const o56 = arguments;
    return n9;
};
const n57 = f53(f0, Reflect, o6, o52, n9);
__probe("step", n57, f53, o52, n51, f15, arr14);
// [repeat_loop]
for (let i59 = 0; i59 < 36; i59++) {
}
__probe("step", n57, f53, o52, n51, f15, arr14);
// [constructor_call]
new f53(Date, arr3);
__probe("step", n57, f53, o52, n51, f15, arr14);
// [const_site]
let n65 = 1.7976931348623157e+308 * 0;
__probe("step", n65, n57, f53, o52, n51, f15);
let n67 = f15(9007199254740991, Date, 9007199254740991, f15);
__probe("changed", n67, n65, n57, f53, o52, n51);
