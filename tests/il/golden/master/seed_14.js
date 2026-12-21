// [builtin_object_instance]
let o1 = new Date();
// [string]
let s2 = "Ë·";
// [boolean]
const b4 = true;
// [property_assignment]
o1.then = parseFloat;
__probe("step", b4, s2, o1);
// [element_update]
o1[-1] -= 0b1000110011000001;
__probe("step", b4, s2, o1);
// [number_conversion]
let f6 = parseFloat;
const n7 = f6(s2);
__probe("step", n7, f6, b4, s2, o1);
// [reassignment]
var n8 = 0b1000110011000001;
__probe("step", n8, n7, f6, b4, s2, o1);
n8 = n7;
__probe("step", n8, n7, f6, b4, s2, o1);
// [callback_property]
o1.valueOf = f6;
__probe("step", n8, n7, f6, b4, s2, o1);
// [update]
n8 ??= n8;
__probe("step", n8, n7, f6, b4, s2, o1);
// [binary]
var n9 = n7 << s2;
__probe("step", n9, n8, n7, f6, b4, s2);
function f10(p11, p12 = Date, p13, p14) {
    for (let [i17, i18] = (() => {
        const n15 = 0;
        const n16 = 1;
    return [n15, n16];
})(); (() => {
        var b19 = i17 < i18;
    return b19;
})(); (() => {
        let n22 = i17++;
        let n23 = i18--;
})()) {
        p13(n8, parseFloat);
        const n29 = 24;
        var o30 = new ArrayBuffer(n29);
        const o31 = o30;
        var n32 = 8;
        const n33 = 8;
        var o35 = new DataView(o31, n32, n33);
        const o36 = o35;
        let b39 = false;
        try {
            const v41 = o36.setBigUint64(7, 4294967294n, b39);
        } catch (e42) {
            __probe("catch", e42, b39, o36, o35, n33, n32);
        }
        let n43 = 24;
        try {
            const v44 = o36.setInt8(n43, 0b1000110011000001);
            const v45 = v44;
        } catch (e46) {
            __probe("catch", e46, n43, b39, o36, o35, n33);
        }
    }
    let n51 = 0x2 % 1;
    var n52 = 127;
    let v53 = p12(p14, n8);
    let b54 = n8 instanceof parseFloat;
    return b4;
}
for (let i55 = 0; i55 < 10; i55++) {
    var b57 = f10(n9, Date, Date, o1);
}
__probe("warm", f10, n9, n8, n7, f6, b4);
// [unbound_function_call]
const f58 = parseFloat.bind(o1);
__probe("step", f58, f10, n9, n8, n7, f6);
// [super_property_update]
var o60 = {
    __proto__: o1,
    m() {
        super.message -= n9;
    },
};
var v62 = o60["m"]();
__probe("step", v62, o60, f58, f10, n9, n8);
// [property_retrieval]
var v63 = o1.then;
__probe("step", v63, v62, o60, f58, f10, n9);
const b64 = f10(n8, f58, f58, o60);
__probe("changed", b64, v63, v62, o60, f58, f10);
