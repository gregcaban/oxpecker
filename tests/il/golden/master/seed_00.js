// [null]
const v0 = null;
// [string]
const s1 = "\ud800";
// [bigint]
const big2 = 8500n;
// [string]
var s3 = "";
// [builtin_object_instance]
let o5 = new Object();
o5.propertyIsEnumerable();
__probe("step", o5, s3, big2, s1, v0);
// [binary]
let n7 = s3 ** s1;
__probe("step", n7, o5, s3, big2, s1, v0);
// [super_property_update]
var o9 = {
    __proto__: o5,
    m() {
        super.m *= n7;
    },
};
const s10 = "m";
const v11 = o9[s10]();
__probe("step", v11, s10, o9, n7, o5, s3);
// [complex_for_loop]
L23: for (var [i14, i15] = (() => {
    var n12 = 0;
    const n13 = 1;
    return [n12, n13];
})(); (() => {
    var b16 = i14 < i15;
    return b16;
})(); (() => {
    i14++;
    var n20 = i15--;
})()) {
    break L23;
}
__probe("step", v11, s10, o9, n7, o5, s3);
// [element_assignment]
o5[5] = o9;
__probe("step", v11, s10, o9, n7, o5, s3);
// [template_string]
const s24 = `\xE9`;
__probe("step", s24, v11, s10, o9, n7, o5);
