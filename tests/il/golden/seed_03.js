// [symbol]
const f1 = Symbol;
f1("'");
var v6 = Symbol.for("1");
let f7 = Symbol;
var v8 = f7.hasInstance;
__probe("step", v8, f7, v6, f1);
// [number_computation]
const n12 = 4;
var n13 = Math.pow(n12, n12);
const n14 = ~f1;
!n14;
let b16 = !n13;
const n17 = ~n12;
__probe("step", n17, b16, n14, n13, n12, v8);
// [binary]
let n18 = "'" | b16;
__probe("step", n18, n17, b16, n14, n13, n12);
// [int32_boundary_arith]
var f19 = function (p20) {
    const n21 = 1073741824;
    let n22 = n21;
    n22++;
    var n25 = n22 | 0;
    var n26 = 0;
    let n27 = n22 >>> n26;
    let n28 = 0;
    return [n22, n25, n27, n22 === (n22 | n28)];
};
var n32 = 1;
var n33 = 0.5;
var n34 = 2147483647;
let arr36 = f19("1");
var arr37 = arr36;
__probe("step", arr37, arr36, n34, n33, n32, f19);
function f38(p39, p40, ...p41) {
    const n42 = 9.007199254740992e15;
    arr36.length = v8;
    p41 += arr37;
    var v43 = Math[7];
    let n46 = 0;
    do {
        0b11111111111111111111111111111111 ?? v43;
        n46++;
    } while ((() => {
        const b51 = n46 < 2;
    return b51;
})());
    return v6;
}
function f52(p53, p54, p55, p56) {
    var v57 = arr36[p54];
    var n58 = 0x2f;
    arr36[7];
    var s60 = arr36.toSource();
    if (p54 !== f19) {
        var n63 = 3221225471;
        if (b16) {
            throw p54;
        }
    } else {
        var f66 = Date;
        const s67 = "Tue Mar 05 2024 10:20:30 GMT-0800 (PST)";
        var n69 = f66.parse(s67);
    }
    const s70 = "";
    return v8;
}
for (let i71 = 0; i71 < 10; i71++) {
    var v73 = f38(n17, n13, arr36);
}
for (let i74 = 0; i74 < 10; i74++) {
    f52("1", "1", 0b11111111111111111111111111111111, arr37);
}
__probe("warm", f52, f38, arr37, arr36, n34, n33);
let v77 = f52("'", "1", n17, n12);
const v78 = f38(n34, n34, Math);
__probe("end", v78, v77, f52, f38, arr37, arr36);
