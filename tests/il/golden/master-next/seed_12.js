// [builtin_object_instance]
var o1 = new Object();
// [float]
const n4 = 2.2250738585072014e-308;
// [boolean]
let b5 = false;
var b6 = false;
__probe("step", b6, b5, n4, o1);
// [super_property_assignment]
var o8 = {
    __proto__: o1,
    m() {
        super[1] = b5;
    },
};
var s9 = "m";
var v10 = o8[s9]();
__probe("step", v10, s9, o8, b6, b5, n4);
// [prototype_overwrite]
var f11 = Object;
let o12 = new f11();
o8.__proto__ = o12;
__probe("step", o12, f11, v10, s9, o8, b6);
// [typed_array]
var o16 = new Uint32Array(52);
__probe("step", o16, o12, f11, v10, s9, o8);
// [for_of_loop]
for (var i17 of v10) {
}
__probe("step", o16, o12, f11, v10, s9, o8);
// [prototype_overwrite]
let f19 = Object;
f19.setPrototypeOf(o12, o8);
__probe("step", f19, o16, o12, f11, v10, s9);
// [computed_super_property]
var o23 = {
    __proto__: o1,
    m() {
        super[o1];
    },
};
let v25 = o23["m"]();
__probe("step", v25, o23, f19, o16, o12, f11);
function f26(p27, p28) {
    var o30 = {
        __proto__: o23,
        m() {
            super.foo ^= 0o400000000000000000;
        },
    };
    let s31 = "m";
    var v32 = o30[s31]();
    o1[0] %= 0o400000000000000000;
    const n33 = 0;
    var n34 = n33;
    return Uint32Array;
}
for (let i35 = 0; i35 < 100; i35++) {
    if ((i35 % 2) == 0) {
        let v42 = v10.__proto__;
        o1[b6];
        o16[0x27d] >>= 0o400000000000000000;
    }
    f26(0o400000000000000000, s9);
}
__probe("end", f26, v25, o23, f19, o16, o12);
