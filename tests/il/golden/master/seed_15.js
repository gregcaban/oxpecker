// [integer]
const n0 = 4294967294;
// [symbol]
var f1 = Symbol;
const v2 = f1.toStringTag;
// [while_loop]
var n6 = 0;
var n7 = n6;
while ((() => {
    var b9 = n7 < 0;
    return b9;
})()) {
    n7++;
}
__probe("step", n7, n6, v2, f1, n0);
// [number_text]
try {
    var s15 = n6.toString(0);
} catch (e16) {
    __probe("catch", e16, n7, n6, v2, f1, n0);
}
__probe("step", n7, n6, v2, f1, n0);
// [numeric_local_type_flip]
function f17(p18, p19) {
    const n20 = 2;
    var n21 = n20;
    var n22 = 255;
    var n23 = n22;
    const n24 = 0;
    var n25 = n24;
    const n27 = n25 < n25 ? n25 : n25;
    n23 = n27;
    const n28 = p19 + n23;
    n21 = n28;
    n25 = n25 + p18;
    n25 = p18 ** 2;
    var o32 = Math;
    var n33 = o32.imul(p19, n25);
    n25 = n33;
    var arr34 = [n21, n23, n25];
    return arr34;
}
const arr36 = [];
var n37 = 2147483647;
try {
    const arr39 = f17(n37, 3);
    let n40 = arr36.push(arr39);
} catch (e41) {
    arr36.push(e41.name);
}
var n45 = 1000000000.0;
try {
    var arr46 = f17(1000000.0, n45);
    arr36.push(arr46);
} catch (e48) {
    const n50 = arr36.push(e48.name);
}
var n51 = 3;
try {
    var arr52 = f17("×Ö¸æQ9", n51);
    const n53 = arr36.push(arr52);
} catch (e54) {
    let v55 = e54.name;
    var n56 = arr36.push(v55);
}
__probe("step", n51, n45, n37, arr36, f17, n7);
