// [builtin_object_instance]
var o1 = new Date();
// [builtin_function]
const f3 = parseFloat;
// [boolean]
var b4 = true;
// [integer]
let n5 = 0b1000110011000001;
// [property_assignment]
o1.then = f3;
__probe("step", n5, b4, f3, o1);
// [element_update]
o1[-1] -= n5;
__probe("step", n5, b4, f3, o1);
// [number_conversion]
let f6 = parseFloat;
var n7 = f6("Ë·");
__probe("step", n7, f6, n5, b4, f3, o1);
// [reassignment]
var n8 = n5;
__probe("step", n8, n7, f6, n5, b4, f3);
n8 = n7;
__probe("step", n8, n7, f6, n5, b4, f3);
// [callback_property]
o1.valueOf = f6;
__probe("step", n8, n7, f6, n5, b4, f3);
// [update]
n8 ??= n8;
__probe("step", n8, n7, f6, n5, b4, f3);
// [binary]
var n9 = n7 << "Ë·";
__probe("step", n9, n8, n7, f6, n5, b4);
function f10(p11, p12 = Date, p13, p14) {
    for (let [i17, i18] = (() => {
        var n15 = 0;
        var n16 = 1;
    return [n15, n16];
})(); (() => {
        const b19 = i17 < i18;
    return b19;
})(); (() => {
        var n22 = i17++;
    i18--;
})()) {
        p13(n8, f3);
        const n29 = 24;
        var o30 = new ArrayBuffer(n29);
        const o31 = o30;
        let n32 = 8;
        const n33 = 8;
        const f34 = DataView;
        var o35 = new f34(o31, n32, n33);
        const o36 = o35;
        const n37 = 7;
        try {
            const v39 = o36.setFloat64(n37, n29);
        } catch (e40) {
            __probe("catch", e40, n37, o36, o35, f34, n33);
        }
        var b42 = false;
        try {
            var n43 = o36.getUint16(24, b42);
            const n44 = n43;
        } catch (e45) {
            __probe("catch", e45, b42, n37, o36, o35, f34);
        }
    }
    var o47 = {
        __proto__: p14,
        m() {
            super.b += n9;
        },
    };
    const s48 = "m";
    o47[s48]();
    var o52 = {
        __proto__: o47,
        m() {
            var v51 = super.hasOwnProperty(n5, p14);
        },
    };
    const s53 = "m";
    o52[s53]();
    p14[p13] = o52;
    return n8 || p14;
}
for (let i56 = 0; i56 < 100; i56++) {
    let v58 = f10(n7, f3, Date, o1);
}
__probe("warm", f10, n9, n8, n7, f6, n5);
// [constructor_call]
var o59 = new Date(n8, f10, f6);
__probe("step", o59, f10, n9, n8, n7, f6);
// [symbol]
var s61 = "10";
Symbol.for(s61);
__probe("step", s61, o59, f10, n9, n8, n7);
// [api_function_call]
let v63 = Symbol(o59, n9);
__probe("step", v63, s61, o59, f10, n9, n8);
// [computed_property_assignment]
o59[n8] = "Ë·";
__probe("step", v63, s61, o59, f10, n9, n8);
// [string]
var s64 = "1e3";
__probe("step", s64, v63, s61, o59, f10, n9);
// [element_assignment]
var arr65 = [1.5, 9007199254740992.0];
o1[1] = f6;
__probe("step", arr65, s64, v63, s61, o59, f10);
// [builtin_object_instance]
var f66 = Date;
new f66();
__probe("step", f66, arr65, s64, v63, s61, o59);
let v68 = f10(s61, Symbol, f3, arr65);
__probe("changed", v68, f66, arr65, s64, v63, s61);
