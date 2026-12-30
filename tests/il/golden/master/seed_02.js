// [undefined]
let v0 = undefined;
// [binary]
let n3 = 4.94065645841246544e-324 >>> 4.94065645841246544e-324;
__probe("step", n3, v0);
// [array_holes]
var arr4 = [, 0o5616, , ,];
var v5 = arr4;
__probe("step", v5, arr4, n3, v0);
// [array_from]
let f6 = Array;
var f7 = function (p8, p9) {
    return p8;
};
var arr10 = f6.from(arr4, f7);
const arr11 = arr10;
__probe("step", arr11, arr10, f7, f6, v5, arr4);
// [computed_property_assignment]
arr4[0o5616] = 0o5616;
__probe("step", arr11, arr10, f7, f6, v5, arr4);
// [function_call]
const v12 = f7(arr10, n3);
__probe("step", v12, arr11, arr10, f7, f6, v5);
// [update]
v5 /= v5;
__probe("step", v12, arr11, arr10, f7, f6, v5);
// [super_property_update]
var arr13 = [arr10, n3, 0o5616, 0o5616, 0o5616];
var o15 = {
    __proto__: arr13,
    m() {
        super.has += v12;
    },
};
o15["m"]();
__probe("step", o15, arr13, v12, arr11, arr10, f7);
