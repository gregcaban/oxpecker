// [float]
const n2 = 4.94065645841246544e-324;
n2 >>> n2;
__probe("step", n2);
// [undefined]
let v4 = undefined;
__probe("step", v4, n2);
// [update]
let v5 = v4;
v5 >>>= undefined;
__probe("step", v5, v4, n2);
// [proxy_operations]
var f7 = function (p8, p9, p10) {
    __probe("step", p10, p9, p8, f7, v5, v4);
    return Reflect.defineProperty(p8, p9, p10);
};
var f12 = function (p13, p14, p15) {
    __probe("step", p15, p14, p13, f12, f7, v5);
    let o16 = Reflect.construct(p13, p14, p15);
    return o16;
};
var f17 = function (p18) {
    __probe("step", p18, f17, f12, f7, v5, v4);
    return Reflect.preventExtensions(p18);
};
var f20 = function (p21) {
    __probe("step", p21, f20, f17, f12, f7, v5);
    const b22 = Reflect.isExtensible(p21);
    return b22;
};
let o25 = new Proxy(Reflect, { defineProperty: f7, construct: f12, preventExtensions: f17, isExtensible: f20 });
const o26 = o25;
try {
    let b28 = "Ð»" in o26;
    const b29 = b28;
    let v31 = Symbol.toStringTag;
    const b33 = delete o26[0];
    const v34 = Reflect.getPrototypeOf(o26);
    const v35 = v34;
    const b37 = Reflect.preventExtensions(o26);
} catch (e38) {
    __probe("catch", e38, o26, o25, f20, f17, f12);
}
__probe("step", o26, o25, f20, f17, f12, f7);
