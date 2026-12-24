// [builtin_object_instance]
let o1 = new Date();
// [builtin_function]
var f3 = parseFloat;
// [boolean]
let b4 = true;
// [integer]
const n5 = 0b1000110011000001;
// [property_assignment]
o1.then = f3;
__probe("step", n5, b4, f3, o1);
// [element_update]
o1[-1] -= n5;
__probe("step", n5, b4, f3, o1);
// [number_computation]
var n8 = +128;
var n9 = Math.round(128);
const n10 = +128;
var n11 = ~b4;
let n12 = ~n10;
let n13 = b4 * b4;
var n14 = Math.abs(n10);
__probe("step", n14, n13, n12, n11, n10, n9);
// [builtin_object_instance]
const f15 = WeakSet;
var o16 = new f15();
__probe("step", o16, f15, n14, n13, n12, n11);
// [special_number]
var n17 = Infinity;
__probe("step", n17, o16, f15, n14, n13, n12);
// [super_property_update]
var o19 = {
    __proto__: o1,
    m() {
        super.next *= n9;
    },
};
var s20 = "m";
const v21 = o19[s20]();
__probe("step", v21, s20, o19, n17, o16, f15);
// [computed_property_removal]
var b22 = delete o16[v21];
__probe("step", b22, v21, s20, o19, n17, o16);
// [complex_for_loop]
for (let i25 = 0, i26 = 1; i25 < i26; (() => {
    const n30 = i25++;
    i26--;
})()) {
    var f35 = function (p36) {
        let v38 = __pause(p36);
        return v38;
    };
    const arr39 = [1, 2];
    const arr40 = arr39.map(f35);
    var arr41 = arr40;
}
__probe("step", b22, v21, s20, o19, n17, o16);
function f42(p43 = 128, {prototype: p44} = o19, p45 = n9) {
    [n8, n8, "Ë·", n13];
    const big47 = 65536n;
    f3("Ë·");
    var n49 = Math >>> b22;
    Date in Math;
    return Math;
}
for (let i51 = 0; i51 < 10; i51++) {
    var o53 = f42(n8, o1);
}
__probe("warm", f42, b22, v21, s20, o19, n17);
// [super_property_update]
var o55 = {
    __proto__: o16,
    m() {
        super.has **= n13;
    },
};
var s56 = "m";
const v57 = o55[s56]();
__probe("step", v57, s56, o55, f42, b22, v21);
// [super_property_retrieval]
var o60 = {
    __proto__: o1,
    m() {
        const v59 = super.c;
    },
};
var v62 = o60["m"]();
__probe("step", v62, o60, v57, s56, o55, f42);
// [constructor_call]
const o63 = new f15();
__probe("step", o63, v62, o60, v57, s56, o55);
// [integer]
"Ë·" + (o16 ? s20 : "m");
let n66 = 0x40;
__probe("step", n66, o63, v62, o60, v57, s56);
// [element_assignment]
[1.5, 9007199254740992.0];
Math[1] = n12;
__probe("step", n66, o63, v62, o60, v57, s56);
// [builtin_object_instance]
var o69 = new Date();
__probe("step", o69, n66, o63, v62, o60, v57);
f42();
