// [symbol]
const s1 = "length";
// [array]
Symbol(s1);
var arr3 = [];
// [builtin_object_instance]
var o6 = new Date();
__probe("step", o6, arr3, s1);
// [unary]
let n8 = 934;
const n9 = n8--;
__probe("step", n9, n8, o6, arr3, s1);
// [symbol]
const f10 = Symbol;
const v11 = f10.Iterator;
__probe("step", v11, f10, n9, n8, o6, arr3);
// [regexp_legacy_text]
var s12 = "x*?y+?";
try {
    let f15 = RegExp;
    const o16 = new f15(s12, "iu");
    var o17 = o16;
    var v19 = o17.exec("(a)\\2");
    let v20 = o17.source;
    var v21 = v20;
} catch (e22) {
    __probe("catch", e22, s12, v11, f10, n9, n8);
}
__probe("step", s12, v11, f10, n9, n8, o6);
// [update]
n8 |= 9007199254740991;
__probe("step", s12, v11, f10, n9, n8, o6);
// [property_retrieval]
const v23 = o6[0];
__probe("step", v23, s12, v11, f10, n9, n8);
// [trivial_function]
var f25 = function () {
    return 934;
};
__probe("step", f25, v23, s12, v11, f10, n9);
function f26(p27, p28 = arr3, p29) {
    const o30 = Math;
    let n31 = 0;
    var n32 = 2.2250738585072014e-308;
    var n33 = "iu" - n32;
    var n34 = o30.max(n33, n31);
    let n35 = +n33;
    n31 * n31;
    var n37 = o30.trunc(n34);
    var o39 = new Map();
    var o52 = {
        n: f10,
        c: n37,
        __proto__: o30,
        9: n33,
        set f(p41) {
            var o43 = { value: s12 };
            let o44 = Reflect;
            let b47 = o44.defineProperty(arguments, "1", o43);
            var v48 = arguments[1];
            let v49 = v48;
        },
        set foo(p51) {
        },
    };
    p28[s1];
    -1000000000000.0;
    const o56 = Math;
    let n57 = 10;
    let n58 = 64;
    !n58;
    var n61 = n57 >> n58;
    [65536];
    const o63 = Math;
    var n64 = 1;
    const b65 = !0.1;
    var b66 = !n64;
    return 0.1;
}
for (let i67 = 0; i67 < 10; i67++) {
    f26(751671.2127682519, arr3, Symbol);
}
__probe("warm", f26, f25, v23, s12, v11, f10);
// [computed_property_assignment]
o6[s12] = 9007199254740991;
__probe("step", f26, f25, v23, s12, v11, f10);
// [number_computation]
let n72 = 1000;
var n73 = 934 >> 934;
const n74 = 1073741824 / n73;
const n75 = Math.round(n73);
var n76 = Math.floor(n74);
const n77 = +1073741824;
let n78 = n76 + n75;
__probe("step", n78, n77, n76, n75, n74, n73);
// [int_array]
o6.getMilliseconds();
const arr80 = [4294967295, -8, 5, 3, 9];
__probe("step", arr80, n78, n77, n76, n75, n74);
// [binary]
const v82 = "(a)\\2" && Date;
__probe("step", v82, arr80, n78, n77, n76, n75);
const n83 = f26(Symbol, v23, f10);
__probe("changed", n83, v82, arr80, n78, n77, n76);
