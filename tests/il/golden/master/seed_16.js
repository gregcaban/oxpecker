// [builtin_object_instance]
const o2 = new WeakMap();
// [computed_super_property]
var o6 = {
    __proto__: o2,
    m() {
        const v5 = super[WeakMap];
    },
};
const v8 = o6["m"]();
__probe("step", v8, o6, o2);
// [binary]
var n9 = o6 | WeakMap;
__probe("step", n9, v8, o6, o2);
const n10 = "m" / WeakMap;
__probe("step", n10, n9, v8, o6, o2);
// [arrow_function]
var f11 = (p12, ...p13) => {
    var n15 = 35;
    var o16 = new Uint16Array(n15);
    return n10;
};
__probe("step", f11, n10, n9, v8, o6, o2);
// [this]
const o17 = this;
__probe("step", o17, f11, n10, n9, v8, o6);
function f18(p19, p20 = f11) {
    const n22 = 1.00000000000000008e-15;
    const o24 = new Set();
    return p20;
}
function f25(p26, p27, p28, ...p29) {
    p27 &&= f11;
    p27 = f18;
    f18 = p27;
    p27 = f18;
    var o30 = Math;
    var n31 = 3221225472;
    const n32 = 0.1;
    !n31;
    var v34 = o17[5];
    var n35 = 42680;
    var s38 = p26.repeat(0);
    return s38;
}
for (let i39 = 0; i39 < 10; i39++) {
    f18(n9, WeakMap);
}
for (let i42 = 0; i42 < 10; i42++) {
    var s44 = f25("m", f18, true, f18);
}
__probe("warm", f25, f18, o17, f11, n10, n9);
f25(v8, WeakMap, n9, f25, n10);
f18(n10, f25);
