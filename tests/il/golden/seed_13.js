// [builtin_object_instance]
const o1 = new WeakSet();
// [computed_property_assignment]
o1[WeakSet] = "-0";
__probe("step", o1);
// [numeric_local_type_flip]
function f3(p4, p5) {
    let v7 = 256;
    var v9 = 256;
    var n11 = 1000;
    n11 = -p5;
    v9 += p4;
    n11 += n11;
    const n13 = n11 * v9;
    v7 = n13;
    v9 = o1;
    v7 = v9 + v9;
    const arr15 = [v7, v9, n11];
    return arr15;
}
const arr16 = [];
const arr17 = arr16;
const n18 = 1;
let n19 = 3;
try {
    arr17.push(f3(n18, n19));
} catch (e22) {
    const n24 = arr17.push(e22.name);
}
var n25 = 0.5;
try {
    arr17.push(f3(n25, 1e+21));
} catch (e29) {
    var n31 = arr17.push(e29.name);
}
try {
    let arr33 = f3(WeakSet, 2147483647);
    arr17.push(arr33);
} catch (e35) {
    var n37 = arr17.push(e35.name);
}
__probe("step", n25, n19, n18, arr17, arr16, f3);
// [int_array]
var arr38 = [3, 1073741824];
__probe("step", arr38, n25, n19, n18, arr17, arr16);
function f39(p40, ...p41) {
    arr16[1] = arr16;
    arr17["!"] = p41;
    return p40;
}
function f42(p43, p44) {
    const o45 = arguments;
    var b47 = delete o45[2];
    const v48 = o45[2];
    var v49 = v48;
    let n50 = f3 / n25;
    var n51 = 0o377777777777777777;
    const v53 = p44 > f39 ? p44 : f39;
    const n55 = 1;
    const n57 = Math.sqrt(n55);
    Math.trunc(p43);
    var n60 = n57 | (n57 ?? n57);
    const f61 = Set;
    new f61();
    return n18;
}
for (let i63 = 0; i63 < 100; i63++) {
    f39(WeakSet, arr38);
}
for (let i66 = 0; i66 < 10; i66++) {
    var n68 = f42(i66, "-0");
}
__probe("warm", f42, f39, arr38, n25, n19, n18);
f42(n18, "-0");
var f70 = f39(f3, arr38);
__probe("end", f70, f42, f39, arr38, n25, n19);
