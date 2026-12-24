// [builtin_object_instance]
let arr3 = new Array(16);
let f4 = Set;
let o5 = new f4();
// [complex_for_loop]
for (var [i10, i11] = (() => {
    let n8 = 0;
    const n9 = 6;
    return [n8, n9];
})(); (() => {
    const b12 = i10 < i11;
    return b12;
})(); (() => {
    const n15 = i10++;
    i11--;
})()) {
}
__probe("step", o5, f4, arr3);
// [activation_pair]
var f20 = function (p21, p22) {
    let n23 = 10;
    var n24 = n23;
    const n25 = 10;
    let n26 = n25;
    n24 += n26;
    const n27 = ~p22;
    n26 = n27;
    let n28 = p21 % n26;
    n26 = n28;
    var n29 = ~n26;
    n26 = n29;
    n24 = ~n26;
    return n24 + n26;
};
var f32 = function (p33, p34) {
    var f35 = () => {
    };
    var n36 = 10;
    var n37 = n36;
    let n39 = 10;
    n37 += n39;
    n39 = ~p34;
    var n41 = p33 % n39;
    n39 = n41;
    n39 = ~n39;
    const n43 = ~n39;
    n37 = n43;
    var n44 = n37 + n39;
    return n44;
};
const n45 = 7;
var n46 = f20(n45, "-0");
let n47 = f32(n45, "-0");
const arr48 = [n46, n47];
var v49 = arr48;
__probe("step", v49, arr48, n47, n46, n45, f32);
// [super_property_update]
var o51 = {
    __proto__: v49,
    m() {
        super.e **= n46;
    },
};
let v53 = o51["m"]();
__probe("step", v53, o51, v49, arr48, n47, n46);
// [regexp_constructor]
var v54 = o51[o5];
var s56 = "\\P{White_Space}\\n[\\s].|\\u017F|\\b";
var s57 = "su";
let o58 = RegExp(s56, s57);
var v61 = o58.exec("abx");
__probe("step", v61, o58, s57, s56, v54, v53);
// [if_else]
if (!v54) {
    let n66 = 5e-324;
    const v67 = Array && n66;
    const n68 = Math.max(n66, 4294967296);
    Math.imul(v67, 4294967296);
    var f70 = RegExp && Array;
    var b71 = !f70;
    let n72 = Math.min(f70, b71);
    const n73 = +b71;
    const arr74 = [, ...v49, ..."", "m", ...v49];
    var arr75 = arr74;
}
__probe("step", v61, o58, s57, s56, v54, v53);
// [binary]
var n76 = "abx" >> undefined;
__probe("step", n76, v61, o58, s57, s56, v54);
function f77(p78, {toJSON: p79, ...p80}, p81, p82) {
    let o83 = arguments;
    o83[3] = n76;
    let v84 = o83[3];
    var v85 = v84;
    let n86 = --v49;
    const arr87 = [1e-15, 1e-15, 2.2250738585072014e-308, 1e-15, 3.0, 1e-15];
    "-0" && n76;
    return RegExp;
}
function f89(p90, p91, {a: {set: p92 = f20, __proto__: {foo: p93, ["򄵵ÅMþ"]: p94} = o5, ...p95} = o5} = arr48, p96) {
    void f20;
    [6];
    return f77;
}
for (let i103 = 0; i103 < 10; i103++) {
    const f105 = f77(arr48, arr48, "-0", f32);
}
for (let i106 = 0; i106 < 10; i106++) {
    f89(n45, arr48, v61, n45);
}
__probe("warm", f89, f77, n76, v61, o58, s57);
f89(n45, arr3, o58, n45);
let f110 = f77(arr48, o51, "", f77);
__probe("end", f110, f89, f77, n76, v61, o58);
