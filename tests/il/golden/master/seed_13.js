// [builtin_object_instance]
let f0 = WeakSet;
var o1 = new f0();
// [string]
let s2 = "-0";
// [computed_property_assignment]
o1[f0] = s2;
__probe("step", s2, o1, f0);
// [numeric_local_type_flip]
function f3(p4, p5) {
    let v7 = 256;
    const n8 = 256;
    var v9 = n8;
    var n11 = 1000;
    n11 = -p5;
    v9 += p4;
    n11 += n11;
    v7 = n11 * v9;
    v9 = o1;
    v7 = v9 + v9;
    return [v7, v9, n11];
}
var arr16 = [];
const arr17 = arr16;
const n19 = 3;
try {
    const arr20 = f3(1, n19);
    arr17.push(arr20);
} catch (e22) {
    const v23 = e22.name;
    let n24 = arr17.push(v23);
}
try {
    const n28 = arr17.push(f3(0.5, 1e+21));
} catch (e29) {
    var v30 = e29.name;
    arr17.push(v30);
}
try {
    arr17.push(f3(f0, 2147483647));
} catch (e35) {
    var v36 = e35.name;
    arr17.push(v36);
}
__probe("step", n19, arr17, arr16, f3, s2, o1);
// [int_array]
let arr38 = [3, 1073741824];
__probe("step", arr38, n19, arr17, arr16, f3, s2);
function f39(p40, ...p41) {
    arr16[1] = arr16;
    arr17["!"] = p41;
    return p40;
}
function f42(p43, p44) {
    f39 **= f39;
    2147483647 >> 1e+21;
    var b47 = arr38 > 1e+21;
    b47 ? arr38 : 1e+21;
    const o49 = Math;
    var n51 = 4096;
    const n52 = o49.sqrt(1);
    o49.trunc(arr38);
    let n54 = n52 ?? n52;
    var n55 = n52 | n54;
    const o57 = new Set();
    return arr17;
}
for (let i58 = 0; i58 < 100; i58++) {
    f39(2147483647);
}
for (let i61 = 0; i61 < 10; i61++) {
    const arr63 = f42(i61, s2);
}
__probe("warm", f42, f39, arr38, n19, arr17, arr16);
f42(1, s2);
const v65 = f39(s2);
__probe("end", v65, f42, f39, arr38, n19, arr17);
