// [builtin_object_instance]
new WeakMap();
// [thenable]
var o7 = {
    then(p5, p6) {
        __probe("step", p6, p5);
        throw true;
    },
};
let f8 = Promise;
var o9 = f8.resolve(o7);
var f10 = function (p11) {
    __probe("step", p11, f10, o9, f8, o7);
    return p11;
};
var f12 = function (p13) {
    __probe("step", p13, f12, f10, o9, f8, o7);
    throw o9;
};
var o14 = o9.then(f10, f12);
var o15 = o14;
__probe("step", o15, o14, f12, f10, o9, f8);
// [binary]
var n16 = f10 % true;
__probe("step", n16, o15, o14, f12, f10, o9);
// [integer]
var n18 = {} ** true;
const n19 = 1;
__probe("step", n19, n18, n16, o15, o14, f12);
// [computed_property_assignment]
o14[f10] = true;
__probe("step", n19, n18, n16, o15, o14, f12);
function f20(p21, p22) {
    o7.then &&= p21;
    return p21;
}
function f23(p24, p25) {
    var f27 = WeakSet;
    new f27();
    p24 = o7;
    const n29 = 4;
    return f20;
}
for (let i30 = 0; i30 < 10; i30++) {
    let n32 = f20(n19, f10);
}
for (let i33 = 0; i33 < 10; i33++) {
    f23(o9, o7);
}
__probe("warm", f23, f20, n19, n18, n16, o15);
var f36 = f23(o14, o7);
const n37 = f20(n18, f10);
__probe("end", n37, f36, f23, f20, n19, n18);
