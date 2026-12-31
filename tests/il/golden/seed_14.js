// [builtin_object_instance]
let f0 = Date;
var o1 = new f0();
// [builtin_function]
const f3 = parseFloat;
// [boolean]
var b4 = true;
// [property_assignment]
o1.then = f3;
__probe("step", b4, f3, o1, f0);
// [element_update]
o1[-1] -= 0b1000110011000001;
__probe("step", b4, f3, o1, f0);
// [number_computation]
var o6 = Math;
const n7 = 128;
var n8 = +n7;
var n9 = o6.round(n7);
const n10 = +n7;
~b4;
~n10;
let n13 = b4 * b4;
o6.abs(n10);
__probe("step", n13, n10, n9, n8, n7, o6);
// [builtin_object_instance]
var f15 = WeakSet;
let o16 = new f15();
__probe("step", o16, f15, n13, n10, n9, n8);
// [special_number]
const n17 = Infinity;
__probe("step", n17, o16, f15, n13, n10, n9);
// [super_property_update]
var o19 = {
    __proto__: o1,
    m() {
        super.next *= n9;
    },
};
var v21 = o19["m"]();
__probe("step", v21, o19, n17, o16, f15, n13);
// [do_while_loop]
delete o16[v21];
var n24 = 0;
do {
    var n26 = n24++;
} while ((() => {
    let n27 = 2;
    let b28 = n24 < n27;
    return b28;
})());
__probe("step", n24, v21, o19, n17, o16, f15);
function f29(p30, p31, p32) {
    for (let i33 of v21) {
        var o35 = arguments;
        var o36 = { value: n10 };
        const o37 = Reflect;
        var b39 = o37.defineProperty(o35, "1", o36);
        var b40 = b39;
        const v41 = o35[1];
        var v42 = v41;
    }
    return p31;
}
for (let i43 = 0; i43 < 100; i43++) {
    f29(f29, 0, o1);
}
__probe("warm", f29, n24, v21, o19, n17, o16);
// [super_method_call]
var o48 = {
    __proto__: o19,
    m() {
        super.hasOwnProperty(n7, o19);
    },
};
const v50 = o48["m"]();
__probe("step", v50, o48, f29, n24, v21, o19);
// [update]
n24 &= n24;
__probe("step", v50, o48, f29, n24, v21, o19);
// [plain_function]
[2.0, 3.0, 2.0, 5e-324, 1.5, 4503599627370496.0, 1e+21];
f0 << o6;
function f53(p54, ...p55) {
    let arr56 = p55.sort();
    const b57 = n17 in o1;
    return f3;
}
const f58 = f53(f15, f53);
__probe("step", f58, f53, v50, o48, f29, n24);
// [binary]
var n59 = n8 >> f0;
__probe("step", n59, f58, f53, v50, o48, f29);
f29(o48, n8, o6);
