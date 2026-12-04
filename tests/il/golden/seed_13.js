// [builtin_object_instance]
let f0 = WeakSet;
var o1 = new f0();
// [string]
let s2 = "-0";
// [callback_property]
o1.valueOf = f0;
__probe("step", s2, o1, f0);
// [direct_call_arity]
function f3(p4, p5) {
    var b7 = p4 === undefined;
    const n8 = 1;
    return b7 ? -n8 : p4;
}
let arr11 = [];
const arr12 = arr11;
function f15() {
    return f3(1000, 256);
}
var v17 = f15();
const n18 = arr12.push(v17);
const v20 = f3(9007199254740992.0);
const n21 = arr12.push(v20);
var v22 = f3(1000, 256, v20);
const n23 = arr12.push(v22);
let v24 = f3();
arr12.push(v24);
var f26 = function (p27, p28) {
    var v30 = p27 * 2;
    const n31 = 0;
    var v32 = p28 | n31;
    return v30 + v32;
};
f3 = f26;
var n35 = arr12.push(f15());
__probe("step", n35, f26, v24, n23, v22, n21);
// [reassignment]
f26 = f3;
__probe("step", n35, f26, v24, n23, v22, n21);
var arr36 = [1000.0, 1.5, 0.1, 1000000000000.0, 1.0, 0.1, 1.5, 0.5, 9007199254740992.0, 1e-15];
function f37(p38, p39) {
    var n40 = +s2;
    return n23;
}
function f41(p42, p43, p44, p45) {
    var b46 = f37 instanceof p44;
    o1[p44] = f0;
    let arr47 = [b46, f0, v17, n21];
    var n50 = 256;
    const n52 = Math.max(Math.sqrt(v20), n35);
    var v53 = v20 / v20;
    var v54 = v53 && p44;
    const n55 = +n35;
    Math.imul(v53, n52);
    return f26;
}
for (let i57 = 0; i57 < 100; i57++) {
    let n59 = f37(n18, arr11);
}
for (let i60 = 0; i60 < 100; i60++) {
    var f62 = f41(arr36, f3, f37, arr12);
}
__probe("warm", f41, f37, arr36, n35, f26, v24);
f41(f37, v24, v24, o1);
const n64 = f37(v22, arr11);
__probe("end", n64, f41, f37, arr36, n35, f26);
