// [undefined]
var v0 = undefined;
// [integer]
let n1 = 0o5616;
4.94065645841246544e-324 >>> 4.94065645841246544e-324;
__probe("step", n1, v0);
// [array_holes]
var arr5 = [, n1, , ,];
__probe("step", arr5, n1, v0);
// [data_view]
let f6 = ArrayBuffer;
let n7 = 24;
const o8 = new f6(n7);
const o9 = o8;
const f10 = DataView;
let o11 = new f10(o9);
const o12 = o11;
try {
    var v14 = o12.setUint8(0, 4.94065645841246544e-324);
    const v15 = v14;
} catch (e16) {
    __probe("catch", e16, o12, o11, f10, o9, o8);
}
try {
    const v19 = o12.setBigInt64(7, 26715n);
    const v20 = v19;
} catch (e21) {
    __probe("catch", e21, o12, o11, f10, o9, o8);
}
var n22 = 24;
try {
    const v24 = o12.setBigUint64(n22, 26715n);
} catch (e25) {
    __probe("catch", e25, n22, o12, o11, f10, o9);
}
__probe("step", n22, o12, o11, f10, o9, o8);
const n27 = 24;
var o28 = new ArrayBuffer(n27);
var o29 = o28;
var o31 = new DataView(o29);
var o32 = o31;
try {
    var v36 = o32.setFloat64(7, n7, true);
} catch (e37) {
    __probe("catch", e37, o32, o31, o29, o28, n27);
}
var b39 = false;
try {
    var n40 = o32.getFloat64(7, b39);
    var n41 = n40;
} catch (e42) {
    __probe("catch", e42, b39, o32, o31, o29, o28);
}
const n43 = 23;
const b44 = false;
try {
    var big46 = o32.getBigUint64(n43, b44);
} catch (e47) {
    __probe("catch", e47, b44, n43, b39, o32, o31);
}
__probe("step", b44, n43, b39, o32, o31, o29);
// [reassignment]
o29[9]--;
o32 = o12;
__probe("step", b44, n43, b39, o32, o31, o29);
// [super_property_update]
var o50 = {
    __proto__: o32,
    m() {
        super.m *= 7;
    },
};
var s51 = "m";
var v52 = o50[s51]();
__probe("step", v52, s51, o50, b44, n43, b39);
// [integer]
let n53 = 0x1;
__probe("step", n53, v52, s51, o50, b44, n43);
