// [array]
var arr0 = [];
// [symbol]
var s2 = "\\";
// [builtin_object_instance]
var v3 = Symbol.for(s2);
const f5 = WeakSet;
var o6 = new f5();
// [number_computation]
let o8 = Math;
const n11 = o8.sqrt(s2 && s2);
var n12 = o8.sqrt(s2);
__probe("step", n12, n11, o8, o6, f5, v3);
// [typed_array]
var o15 = new Uint8Array(35);
__probe("step", o15, n12, n11, o8, o6, f5);
// [builtin]
let f17 = EvalError;
__probe("step", f17, o15, n12, n11, o8, o6);
// [super_property_update]
var o19 = {
    __proto__: o6,
    m() {
        super.f ??= 2;
    },
};
const s20 = "m";
let v21 = o19[s20]();
__probe("step", v21, s20, o19, f17, o15, n12);
// [array_holes]
const arr22 = [, ,];
let arr23 = arr22;
__probe("step", arr23, arr22, v21, s20, o19, f17);
// [int32_coerce]
const n24 = 0xffffffff;
const n25 = n12 & n24;
__probe("step", n25, n24, arr23, arr22, v21, s20);
// [compare_with_if_else]
const b26 = 35 == Uint8Array;
if (b26) {
} else {
    var o30 = {
        __proto__: o6,
        m() {
            super[42] >>= n24;
        },
    };
    o30["m"]();
    var n34 = 1073741823;
    s20 ?? n34;
}
__probe("step", b26, n25, n24, arr23, arr22, v21);
function f36(p37, p38, p39) {
    function f40(p41, p42, p43, p44) {
        p44[v3] = o15;
        return p42;
    }
    var v45 = f40(Uint8Array, o8, n25, o15);
    const b46 = delete arr0[8];
    arr0[0] = n12;
    v45[o6] = Symbol;
    var n48 = 0;
    return arr0;
}
for (let i49 = 0; i49 < 100; i49++) {
    var n52 = i49 % 2;
    var n53 = 0;
    var b54 = n52 == n53;
    if (b54) {
        new Uint8Array(60);
    }
    f36("", Uint8Array, n11);
}
__probe("end", f36, b26, n25, n24, arr23, arr22);
