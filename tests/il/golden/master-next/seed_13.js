// [builtin_object_instance]
var o1 = new WeakSet();
// [string]
const s2 = "-0";
// [callback_property]
o1.valueOf = WeakSet;
__probe("step", s2, o1);
// [numeric_local_type_flip]
function f3(p4, p5) {
    let v7 = 256;
    var v9 = 256;
    let n10 = 1000;
    var n11 = n10;
    let n12 = -p5;
    n11 = n12;
    v9 += p4;
    n11 += n11;
    var n13 = n11 * v9;
    v7 = n13;
    v9 = o1;
    const v14 = v9 + v9;
    v7 = v14;
    var arr15 = [v7, v9, n11];
    return arr15;
}
const arr16 = [];
const arr17 = arr16;
var n18 = 1;
var n19 = 3;
try {
    const arr20 = f3(n18, n19);
    const n21 = arr17.push(arr20);
} catch (e22) {
    arr17.push(e22.name);
}
var n25 = 0.5;
let n26 = 1e+21;
try {
    var arr27 = f3(n25, n26);
    arr17.push(arr27);
} catch (e29) {
    const v30 = e29.name;
    arr17.push(v30);
}
try {
    arr17.push(f3(WeakSet, 2147483647));
} catch (e35) {
    let v36 = e35.name;
    arr17.push(v36);
}
__probe("step", n26, n25, n19, n18, arr17, arr16);
// [int_array]
let arr38 = [3, 1073741824];
__probe("step", arr38, n26, n25, n19, n18, arr17);
function f39(p40, ...p41) {
    arr38[n26] -= n19;
    arr17["!"] = p41;
    return p40;
}
function f42(p43, p44) {
    var f45 = function (p46) {
        const v47 = p46.raw;
        let v48 = v47;
        __probe("step", v48, v47, p46, f45, p44, p43);
        return p46;
    };
    let arr49 = f45`10${o1}é`;
    let arr50 = arr49;
    var f51 = function () {
        return arr50;
    };
    var v52 = arr50.find(f39, s2);
    return f45;
}
for (let i53 = 0; i53 < 10; i53++) {
    let f55 = f39(f42);
}
for (let i56 = 0; i56 < 10; i56++) {
    let f58 = f42(n18, s2);
}
__probe("warm", f42, f39, arr38, n26, n25, n19);
f42(2147483647, s2);
let f60 = f39(f39);
__probe("end", f60, f42, f39, arr38, n26, n25);
