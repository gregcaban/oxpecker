// [builtin_object_instance]
var o1 = new Object();
// [boolean]
let b5 = false;
__probe("step", b5, o1);
// [super_method_call]
var o9 = {
    __proto__: o1,
    m() {
        super.valueOf(parseFloat, this);
    },
};
const v11 = o9["m"]();
__probe("step", v11, o9, b5, o1);
// [for_in_loop]
for (let i12 in o9) {
    var o16 = {
        x: v11,
        b() {
            var n15 = 4096;
            o1[v11] = 2.2250738585072014e-308;
            return i12;
        },
    };
    var o18 = {
        __proto__: o1,
        m() {
            super.foo += 2.2250738585072014e-308;
        },
    };
    const v20 = o18["m"]();
}
__probe("step", v11, o9, b5, o1);
// [update]
let v21 = 0o400000000000000000;
v21 &&= v21;
__probe("step", v21, v11, o9, b5, o1);
// [regexp_tree]
let o22 = /(?:(?<=^\t|(?:)\u{10FFFF}))/su;
// [string_split]
let arr24 = ("-0\n").split(o22);
var arr25 = arr24;
__probe("step", arr25, arr24, o22, v21, v11, o9);
// [prototype_overwrite]
const o27 = new Object();
let f28 = Object;
var o29 = f28.setPrototypeOf(o9, o27);
__probe("step", f28, o27, arr25, arr24, o22, v21);
// [prototype_access]
const v30 = o29.__proto__;
__probe("step", v30, o29, f28, o27, arr25, arr24);
// [regexp_exec]
var b33 = o22.test("");
__probe("step", b33, v30, o29, f28, o27, arr25);
function f34(p35, p36) {
    v21 = b5;
    delete arr25[o27];
    b5 & o1;
    let n39 = 0;
    var n40 = n39;
    return 0o400000000000000000;
}
for (let i41 = 0; i41 < 10; i41++) {
    if (i41 == 6) {
    }
    f34("m", "-0\n");
}
__probe("end", f34, b33, v30, o29, f28, o27);
