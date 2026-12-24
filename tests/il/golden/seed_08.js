// [builtin_object_instance]
const f2 = Array;
new f2(16);
let f4 = Set;
let o5 = new f4();
// [string]
var s7 = "򄵵ÅMþ";
// [complex_for_loop]
for (var [i10, i11] = (() => {
    var n9 = 6;
    return [0, n9];
})(); (() => {
    var b12 = i10 < i11;
    return b12;
})(); (() => {
    let n15 = i10++;
    var n16 = i11--;
})()) {
}
__probe("step", s7, o5, f4, f2);
// [activation_pair]
var f20 = function (p21, p22) {
    var n24 = 10;
    var n25 = 10;
    let n26 = n25;
    n24 += n26;
    n26 = ~p22;
    n26 = p21 % n26;
    const n29 = ~n26;
    n26 = n29;
    let n30 = ~n26;
    n24 = n30;
    const n31 = n24 + n26;
    return n31;
};
var f32 = function (p33, p34) {
    var f35 = () => {
    };
    var n37 = 10;
    let n38 = 10;
    let n39 = n38;
    n37 += n39;
    n39 = ~p34;
    n39 = p33 % n39;
    n39 = ~n39;
    n37 = ~n39;
    return n37 + n39;
};
var n46 = f20(7, "-0");
var n47 = f32(7, "-0");
var arr48 = [n46, n47];
var arr49 = arr48;
__probe("step", arr49, arr48, n47, n46, f32, f20);
// [super_property_update]
var o51 = {
    __proto__: arr49,
    m() {
        super.e **= n46;
    },
};
const v53 = o51["m"]();
__probe("step", v53, o51, arr49, arr48, n47, n46);
// [computed_property_retrieval]
const v54 = o51[o5];
__probe("step", v54, v53, o51, arr49, arr48, n47);
// [regexp_constructor]
let f55 = RegExp;
var s56 = "\\P{White_Space}\\n[\\s].|\\u017F|\\b";
const o58 = f55(s56, "su");
let s59 = "abx";
let v60 = o58.exec(s59);
var v61 = v60;
__probe("step", v61, v60, s59, o58, s56, f55);
// [if_else]
if (!v54) {
    var o64 = Math;
    var n66 = 5e-324;
    let v67 = f2 && n66;
    let n68 = o64.max(n66, 4294967296);
    let n69 = o64.imul(v67, 4294967296);
    const f70 = f55 && f2;
    var b71 = !f70;
    o64.min(f70, b71);
    +b71;
    var arr74 = [, ...arr49, ..."", "m", ...arr49];
    var arr75 = arr74;
}
__probe("step", v61, v60, s59, o58, s56, f55);
var n76 = s59 >> undefined;
function f77(p78, {toJSON: p79}, p80, p81) {
    let f82 = Object;
    var o84 = { get: p81, enumerable: true };
    var o87 = { value: n76, enumerable: true, configurable: false };
    var o88 = { length: o84, a: o87 };
    try {
        let v89 = null;
        const o91 = f82.create(v89, o88);
    } catch (e92) {
        __probe("catch", e92, o88, o87, o84, f82, p81);
    }
    return "su";
}
function f93({set: p94 = n47, done: p95, next: p96}, p97, p98, p99) {
    return "-0";
    var o105 = {
        a: 10,
        get g() {
            var n102 = this.a;
            let n103 = 2;
            let n104 = n102 * n103;
            return n104;
        },
    };
    let n106 = 9007199254740992.0;
    var o107 = { a: n106 };
    var o112 = {
        __proto__: o105,
        m(p109) {
            super.a = 5;
            return this.a;
        },
    };
    var o113 = o112;
    const s114 = "a";
    const s115 = "m";
    const v116 = o113[s115](s114);
    var v117 = v116;
    let v118 = o113.a;
    var n119 = o105.a;
    const n120 = o107.a;
    var arr122 = [v118, n119, n120];
    return v117;
}
for (let i123 = 0; i123 < 10; i123++) {
    let s125 = f77(v53, arr49, "-0", f32);
}
for (let i126 = 0; i126 < 100; i126++) {
    var s128 = f93(o5, arr48, f93, s56);
}
__probe("warm", f93, f77, n76, v61, v60, s59);
f93(arr49, arr49, f93, "su");
f77(arr49, arr49, "m", v54);
