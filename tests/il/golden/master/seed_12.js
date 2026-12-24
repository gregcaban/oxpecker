// [builtin_object_instance]
const o1 = new Object();
// [integer]
let n2 = 0o400000000000000000;
// [builtin_function]
var f3 = parseFloat;
// [float]
var n4 = 2.2250738585072014e-308;
// [boolean]
var b6 = false;
__probe("step", b6, n4, f3, n2, o1);
// [super_property_assignment]
var o8 = {
    __proto__: o1,
    m() {
        super[1] = false;
    },
};
let s9 = "m";
var v10 = o8[s9]();
__probe("step", s9, o8, b6, n4, f3, n2);
// [prototype_overwrite]
var o12 = new Object();
o8.__proto__ = o12;
__probe("step", o12, v10, s9, o8, b6, n4);
// [typed_array]
let f14 = Uint32Array;
new f14(52);
__probe("step", f14, o12, v10, s9, o8, b6);
// [for_of_loop]
for (var i17 of v10) {
}
__probe("step", f14, o12, v10, s9, o8, b6);
// [prototype_overwrite]
let o20 = Object.setPrototypeOf(o12, o8);
__probe("step", o20, f14, o12, v10, s9, o8);
// [computed_super_property]
var o23 = {
    __proto__: o1,
    m() {
        let v22 = super[o1];
    },
};
var s24 = "m";
const v25 = o23[s24]();
__probe("step", v25, s24, o23, o20, f14, o12);
function f26(p27, p28) {
    var o30 = {
        __proto__: o23,
        m() {
            super.foo ^= n2;
        },
    };
    o30["m"]();
    o1[0] %= n2;
    var n34 = 0;
    return f14;
}
for (let i35 = 0; i35 < 100; i35++) {
    let n38 = i35 % 2;
    if (n38 == 0) {
        [1000.0, 1000.0];
        const n43 = 0x9bf;
    }
    f26(Object, s9);
}
__probe("end", f26, v25, s24, o23, o20, f14);
