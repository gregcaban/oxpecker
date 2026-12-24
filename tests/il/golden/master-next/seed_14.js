// [builtin_object_instance]
var o1 = new Date();
// [string]
let s2 = "Ë·";
// [builtin_function]
let f3 = parseFloat;
// [integer]
const n5 = 0b1000110011000001;
// [property_assignment]
o1.then = f3;
__probe("step", n5, f3, s2, o1);
// [element_update]
o1[-1] -= n5;
__probe("step", n5, f3, s2, o1);
// [number_computation]
let n7 = 128;
const n8 = +n7;
const n9 = Math.round(n7);
var n10 = +n7;
const n11 = ~true;
const n12 = ~n10;
var n13 = true * true;
let n14 = Math.abs(n10);
__probe("step", n14, n13, n12, n11, n10, n9);
// [builtin_object_instance]
let f15 = WeakSet;
var o16 = new f15();
__probe("step", o16, f15, n14, n13, n12, n11);
// [super_property_update]
var o19 = {
    __proto__: o1,
    m() {
        super.next *= n9;
    },
};
const s20 = "m";
var v21 = o19[s20]();
__probe("step", v21, s20, o19, o16, f15, n14);
// [computed_property_removal]
var b22 = delete o16[v21];
__probe("step", b22, v21, s20, o19, o16, f15);
// [complex_for_loop]
for (let [i25, i26] = (() => {
    var n23 = 0;
    const n24 = 1;
    return [n23, n24];
})(); i25 < i26; (() => {
    i25++;
    const n31 = i26--;
})()) {
    var f35 = function (p36) {
        return __pause(p36);
    };
    let arr39 = [1, 2];
    var arr41 = arr39.map(f35);
}
__probe("step", b22, v21, s20, o19, o16, f15);
function f42(p43 = n7, {prototype: p44 = n14} = Math, p45) {
    var o47 = {
        __proto__: o19,
        m() {
            super.b += Infinity;
        },
    };
    let s48 = "m";
    const v49 = o47[s48]();
    var o52 = {
        __proto__: o47,
        m() {
            super.hasOwnProperty(n8, b22);
        },
    };
    o52["m"]();
    Math[s20] = v49;
    return n13 || b22;
}
for (let i56 = 0; i56 < 100; i56++) {
    const v58 = f42(n13, Math, n8);
}
__probe("warm", f42, b22, v21, s20, o19, o16);
// [primitive_method_call]
var n59 = n7.valueOf();
__probe("step", n59, f42, b22, v21, s20, o19);
// [super_property_update]
var o61 = {
    __proto__: o16,
    m() {
        super.has **= n14;
    },
};
let s62 = "m";
let v63 = o61[s62]();
__probe("step", v63, s62, o61, n59, f42, b22);
// [super_property_retrieval]
var o66 = {
    __proto__: o1,
    m() {
        var v65 = super.c;
    },
};
const s67 = "m";
o66[s67]();
__probe("step", s67, o66, v63, s62, o61, n59);
// [string]
var s69 = "\\";
__probe("step", s69, s67, o66, v63, s62, o61);
var v70 = f42(n13, o66, n12);
__probe("changed", v70, s69, s67, o66, v63, s62);
