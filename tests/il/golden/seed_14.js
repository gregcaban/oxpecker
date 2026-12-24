// [builtin_object_instance]
const o1 = new Date();
// [string]
var s2 = "Ë·";
// [boolean]
var b4 = true;
// [integer]
const n5 = 0b1000110011000001;
// [property_assignment]
o1.then = parseFloat;
__probe("step", n5, b4, s2, o1);
// [element_update]
o1[-1] -= n5;
__probe("step", n5, b4, s2, o1);
// [number_computation]
const n8 = +128;
var n9 = Math.round(128);
var n10 = +128;
let n11 = ~b4;
~n10;
var n13 = b4 * b4;
let n14 = Math.abs(n10);
__probe("step", n14, n13, n11, n10, n9, n8);
// [builtin_object_instance]
const f15 = WeakSet;
var o16 = new f15();
__probe("step", o16, f15, n14, n13, n11, n10);
// [super_property_update]
var o19 = {
    __proto__: o1,
    m() {
        super.next *= n9;
    },
};
var v21 = o19["m"]();
__probe("step", v21, o19, o16, f15, n14, n13);
// [computed_property_removal]
const b22 = delete o16[v21];
__probe("step", b22, v21, o19, o16, f15, n14);
// [complex_for_loop]
for (let [i25, i26] = (() => {
    var n23 = 0;
    let n24 = 1;
    return [n23, n24];
})(); (() => {
    let b27 = i25 < i26;
    return b27;
})(); (() => {
    var n30 = i25++;
    const n31 = i26--;
})()) {
    var f35 = function (p36) {
        var v38 = __pause(p36);
        return v38;
    };
    var arr39 = [1, 2];
    const arr40 = arr39.map(f35);
    var arr41 = arr40;
}
__probe("step", b22, v21, o19, o16, f15, n14);
function f42(p43 = 128, {prototype: p44} = o19, p45 = n9) {
    var o47 = {
        __proto__: o19,
        m() {
            super.b += Infinity;
        },
    };
    o47["m"]();
    [1073741824, 2, 65536, 6, 127, 128, -3, 65535, 8, -10];
    const o51 = arguments;
    var b53 = delete o51[2];
    let v54 = o51[2];
    var v55 = v54;
    return;
    return;
    const f56 = Symbol;
    var s57 = "10";
    f56.for(s57);
    return "m";
}
for (let i59 = 0; i59 < 100; i59++) {
    const v61 = f42();
}
__probe("warm", f42, b22, v21, o19, o16, f15);
// [constructor_call]
new f15();
__probe("step", f42, b22, v21, o19, o16, f15);
// [property_update]
o16.done **= n5;
__probe("step", f42, b22, v21, o19, o16, f15);
// [string]
var s63 = "abc";
__probe("step", s63, f42, b22, v21, o19, o16);
v21(parseFloat, parseFloat, n10);
var v65 = f42();
__probe("changed", v65, s63, f42, b22, v21, o19);
