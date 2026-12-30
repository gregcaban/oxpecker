// [symbol]
var arr0 = [];
var f1 = Symbol;
const s2 = "\\";
// [builtin_object_instance]
f1.for(s2);
var f5 = WeakSet;
var o6 = new f5();
// [number_computation]
var o8 = Math;
let n9 = 2;
var n11 = o8.sqrt(s2 && s2);
let n12 = o8.sqrt(s2);
__probe("step", n12, n11, n9, o8, o6, f5);
// [trivial_function]
var f13 = function () {
    return n11;
};
__probe("step", f13, n12, n11, n9, o8, o6);
// [integer]
let n14 = 0xbfffffff;
__probe("step", n14, f13, n12, n11, n9, o8);
// [element_assignment]
o6[-2] = f5;
__probe("step", n14, f13, n12, n11, n9, o8);
// [super_property_update]
var o16 = {
    __proto__: arr0,
    m() {
        super.value += n11;
    },
};
const v18 = o16["m"]();
__probe("step", v18, o16, n14, f13, n12, n11);
// [builtin]
("").matchAll(v18);
let f20 = Boolean;
__probe("step", f20, v18, o16, n14, f13, n12);
function f21(p22, p23) {
    let n24 = 0;
    var n25 = n24;
    return n14;
}
for (let i26 = 0; i26 < 10; i26++) {
    var b31 = (i26 % 5) == 0;
    if (b31) {
    }
    var n34 = f21(b31, f20);
}
__probe("end", f21, f20, v18, o16, n14, f13);
