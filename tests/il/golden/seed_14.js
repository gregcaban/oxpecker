// [builtin_object_instance]
var o1 = new Date();
// [integer]
let n5 = 0b1000110011000001;
// [object_static]
var arr7 = Object.values(o1);
__probe("step", arr7, n5, o1);
// [type_test]
const s8 = typeof n5;
var b10 = s8 === "string";
__probe("step", b10, s8, arr7, n5, o1);
// [builtin_object_instance]
const f12 = Array;
let arr13 = new f12(2);
__probe("step", arr13, f12, b10, s8, arr7, n5);
// [element_assignment]
o1[3] = arr7;
__probe("step", arr13, f12, b10, s8, arr7, n5);
// [number_computation]
var b17 = !4294967295;
var n18 = -b17;
var b19 = !arr7;
var n20 = s8 * 4294967295;
b10 % n18;
let v22 = b19 + n20;
let b23 = !n20;
__probe("step", b23, v22, n20, b19, n18, b17);
function f24(p25, p26) {
    p25--;
    const s28 = "length";
    var o30 = {
        __proto__: arr7,
        m() {
            super.length -= n18;
        },
    };
    let v32 = o30["m"]();
    const n33 = 0o171600;
    p26 = Date;
    const f34 = Date;
    const n36 = 12;
    const o37 = new f34(1970, n36);
    var o38 = o37;
    let v39 = v32[10];
    return b10;
}
for (let i40 = 0; i40 < 10; i40++) {
    let b42 = f24(arr13, s8);
}
__probe("warm", f24, b23, v22, n20, b19, n18);
const n45 = 8;
var n46 = 4503599627370496.0;
var n47 = n46 << 2;
var n48 = Math.trunc(n47);
const b49 = !n47;
2 - n48;
Math.max(n48, b17);
__probe("step", b49, n48, n47, n46, n45, f24);
// [do_while_loop]
const n52 = 0;
var n53 = n52;
do {
    n53++;
} while ((() => {
    let n56 = 5;
    return n53 < n56;
})());
__probe("step", n53, n52, b49, n48, n47, n46);
var b58 = f24(Math, "Ë·");
__probe("changed", b58, n53, n52, b49, n48, n47);
