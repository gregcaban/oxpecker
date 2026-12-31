// [builtin_object_instance]
var o2 = new WeakMap();
// [boolean]
const b3 = true;
// [computed_super_property]
var o6 = {
    __proto__: o2,
    m() {
        super[WeakMap];
    },
};
let s7 = "m";
var v8 = o6[s7]();
__probe("step", v8, s7, o6, b3, o2);
// [binary]
var n9 = o6 | WeakMap;
__probe("step", n9, v8, s7, o6, b3, o2);
let n10 = s7 / WeakMap;
__probe("step", n10, n9, v8, s7, o6, b3);
// [compare_with_if_else]
var b11 = b3 === n10;
if (b11) {
    delete o6.m;
} else {
    const f15 = Array;
}
__probe("step", b11, n10, n9, v8, s7, o6);
function f16(p17, p18) {
    [1000, 1, 2147483648];
    var f20 = Set;
    new f20();
    return p18;
}
function f22(p23, p24, p25, ...p26) {
    const b27 = !n9;
    f16(b27, n10);
    var b = p24;
    with ({ b: b }) {
        let v32 = b();
        const s33 = typeof b;
        let s34 = s33;
        const o35 = o6.__proto__;
        new WeakMap();
    }
    return s7;
}
for (let i37 = 0; i37 < 100; i37++) {
    const n39 = f16(255n, i37);
}
for (let i40 = 0; i40 < 100; i40++) {
    f22(s7, f22, n9);
}
__probe("warm", f22, f16, b11, n10, n9, v8);
const s43 = f22(s7, f22, o2, o2, WeakMap, f16);
f16(f16, n10);
__probe("end", s43, f22, f16, b11, n10, n9);
