undefined ** 0.5;
__probe("step");
// [chained_reassignments]
let n3 = 0.5;
__probe("step", n3);
// [binary]
var n4 = undefined | 0.5;
__probe("step", n4, n3);
// [trivial_function]
var v5 = n4 || undefined;
var f6 = function () {
    return n4;
};
__probe("step", f6, v5, n4, n3);
// [builtin_object_instance]
let o8 = new Date();
// [method_call]
const n9 = o8.getFullYear();
__probe("step", n9, o8, f6, v5, n4, n3);
// [reassignment]
n3 = 0.5;
__probe("step", n9, o8, f6, v5, n4, n3);
function f10({prototype: p11 = f6, x: p12, e: p13 = f6}, p14 = o8) {
    const o15 = /\{(?:(?<g1>.|\*.(?:)Z|K\uD800\p{sc=Cyrillic})\u2028)*/gmu;
    var f16 = function (p17, p18) {
        p17(0.5);
    };
    var o21 = new Promise(f16);
    const o22 = o21;
    const f23 = Date;
    const o24 = new f23();
    ({__proto__: o24[o24]} = o22);
    return o22;
}
function f25(p26, p27, p28, p29) {
    const n34 = 2 | Math.imul(4096, Math);
    Math.imul(n34, Math);
    const n36 = Math & 4096;
    const n37 = Math.pow(n34, Math);
    let n38 = +n34;
    const arr40 = [...p26];
    f10 = f6;
    p29 = f10;
    const arr41 = [2147483646, -3, 255];
    const n42 = 0b11000100101100;
    var o43 = /a/gu;
    var v46 = RegExp.prototype;
    const v48 = v46.exec;
    var f49 = function (p50) {
        __probe("step", p50, f49, v48, v46, o43, n42);
        var o51 = this;
        let v52 = v48.call(o51, p50);
        return v52;
    };
    o43.exec = f49;
    try {
        var v53 = ("xa a0").match(o43);
        const v54 = v53;
    } catch (e55) {
        __probe("catch", e55, f49, v48, v46, o43, n42);
    }
    return 2;
}
for (let i56 = 0; i56 < 10; i56++) {
    var v58 = f10(v5, i56);
}
for (let i59 = 0; i59 < 10; i59++) {
    let arr61 = [o8, o8, 0.5];
    f25(f25, arr61, f10, arr61);
}
__probe("warm", f25, f10, n9, o8, f6, v5);
// [array]
var arr63 = [n4];
f25(undefined, arr63, Date, arr63);
f10(arr63, n3, f6);
__probe("end", arr63, f25, f10, n9, o8, f6);
