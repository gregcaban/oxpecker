// [undefined]
let v0 = undefined;
// [binary]
const n3 = 4.94065645841246544e-324 >>> 4.94065645841246544e-324;
__probe("step", n3, v0);
// [array_holes]
var arr4 = [, 0o5616, , ,];
var v5 = arr4;
__probe("step", v5, arr4, n3, v0);
// [data_view]
var n7 = 24;
let o8 = new ArrayBuffer(n7);
const o9 = o8;
var o11 = new DataView(o9);
const o12 = o11;
let n13 = 0;
try {
    let v14 = o12.setUint8(n13, 4.94065645841246544e-324);
    const v15 = v14;
} catch (e16) {
    __probe("catch", e16, n13, o12, o11, o9, o8);
}
let n17 = 7;
const b18 = true;
try {
    let v19 = o12.setFloat32(n17, n3, b18);
    const v20 = v19;
} catch (e21) {
    __probe("catch", e21, b18, n17, n13, o12, o11);
}
var b23 = false;
try {
    const v25 = o12.setUint32(23, n7, b23);
} catch (e26) {
    __probe("catch", e26, b23, b18, n17, n13, o12);
}
__probe("step", b23, b18, n17, n13, o12, o11);
// [computed_method_call]
const v28 = arr4["toString"]();
__probe("step", v28, b23, b18, n17, n13, o12);
// [property_configuration]
Object.defineProperty(o11, "done", { get: ArrayBuffer, set: ArrayBuffer });
__probe("step", v28, b23, b18, n17, n13, o12);
// [reassignment]
o11[9]--;
v5 = v28;
__probe("step", v28, b23, b18, n17, n13, o12);
// [super_property_update]
var o31 = {
    __proto__: o12,
    m() {
        super.m *= n17;
    },
};
var s32 = "m";
o31[s32]();
__probe("step", s32, o31, v28, b23, b18, n17);
