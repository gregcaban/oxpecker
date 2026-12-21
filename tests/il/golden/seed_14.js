// [builtin_object_instance]
var f0 = Date;
var o1 = new f0();
// [string]
var s2 = "Ë·";
// [builtin_function]
var f3 = parseFloat;
// [boolean]
const b4 = true;
// [integer]
const n5 = 0b1000110011000001;
// [property_assignment]
o1.then = f3;
__probe("step", n5, b4, f3, s2, o1, f0);
// [builtin_object_instance]
var v6 = o1[-1];
var f7 = Map;
const o8 = new f7();
__probe("step", o8, f7, v6, n5, b4, f3);
// [object_literal]
var o18 = {
    f: b4,
    b: f7,
    5: f0,
    g() {
        let b12 = typeof n5 === "string";
        return f0;
    },
    set a(p14) {
        var o17 = new Int16Array(46);
    },
};
__probe("step", o18, o8, f7, v6, n5, b4);
// [unbound_function_call]
var arr19 = [f0];
let v20 = f0.apply(o18, arr19);
__probe("step", v20, arr19, o18, o8, f7, v6);
function f21(p22, {42: p23, toJSON: p24, d: p25 = o18}) {
    var f26 = function (p27, p28) {
        var n29 = 2147483647;
        let n30 = n29;
        var n31 = 1000;
        let n32 = n31;
        let n33 = 0;
        const n34 = p28 >>> n33;
        n32 = n34;
        n32 = n30 < n30 ? n30 : n30;
        n32 = n30 * n30;
        let b38 = n30 < p28;
        n32 = b38 ? n30 : p28;
        var n40 = ~n30;
        n32 = n40;
        return n30 + n32;
    };
    var f42 = function (p43, p44) {
        const v46 = arguments[0];
        const v47 = v46;
        const n48 = 2147483647;
        let n49 = n48;
        let n50 = 1000;
        let n51 = n50;
        let n52 = 0;
        n51 = p44 >>> n52;
        let b54 = n49 < n49;
        let n55 = b54 ? n49 : n49;
        n51 = n55;
        n51 = n49 * n49;
        let b57 = n49 < p44;
        var n58 = b57 ? n49 : p44;
        n51 = n58;
        n51 = ~n49;
        var n60 = n49 + n51;
        return n60;
    };
    const arr65 = [f26(1000, s2), f42(1000, s2)];
    p23 &= arr65;
    let n67 = 8;
    let n68 = 4503599627370496.0;
    var n69 = n68 << arr19;
    var n70 = Math.trunc(n69);
    var b71 = !n69;
    arr19 - n70;
    Math.max(n70, p25);
    f26 << b71;
    var arr77 = new Array(11);
    let s78 = "\\";
    var s79 = "abc";
    v6(b4, n5, p25);
    return f7;
}
for (let i81 = 0; i81 < 10; i81++) {
    f21(f0, o18);
}
__probe("warm", f21, v20, arr19, o18, o8, f7);
// [builtin_object_instance]
let f84 = Date;
let o85 = new f84();
__probe("step", o85, f84, f21, v20, arr19, o18);
// [conditional_throw]
if (v20) {
    throw o8;
}
__probe("step", o85, f84, f21, v20, arr19, o18);
// [super_property_assignment]
var o88 = {
    __proto__: o1,
    m() {
        super.hasOwnProperty = o1;
    },
};
o88["m"]();
__probe("step", o88, o85, f84, f21, v20, arr19);
// [super_method_call]
var o93 = {
    __proto__: o85,
    m() {
        super.toString(o18, f0);
    },
};
let s94 = "m";
o93[s94]();
__probe("step", s94, o93, o88, o85, f84, f21);
const f96 = f21(f21, o93);
__probe("changed", f96, s94, o93, o88, o85, f84);
