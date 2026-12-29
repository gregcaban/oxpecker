// [builtin_object_instance]
const f0 = WeakSet;
var o1 = new f0();
// [callback_property]
o1.valueOf = f0;
__probe("step", o1, f0);
// [property_site_shape_change]
var o4 = { a: 1000 };
let o5 = o4;
var f6 = function (p7) {
    return p7.a + 1;
};
const arr12 = [];
for (let i13 = 0; i13 < 3; i13++) {
    var n16 = arr12.push(f6(o5));
}
const arr17 = [256];
o5 = arr17;
var n19 = arr12.push(f6(o5));
__probe("step", n19, arr17, arr12, f6, o5, o4);
// [type_test]
var s20 = typeof o5;
s20 === "number";
__probe("step", s20, n19, arr17, arr12, f6, o5);
// [for_of_loop]
for (let i23 of o5) {
}
__probe("step", s20, n19, arr17, arr12, f6, o5);
// [regexp_tree]
var o25 = /a/gy;
__probe("step", o25, s20, n19, arr17, arr12, f6);
// [computed_property_update]
o5[n19] *= n19;
__probe("step", o25, s20, n19, arr17, arr12, f6);
o25[-2];
function f28(p29 = f6, p30) {
    p30 /= p30;
    var v33 = JSON.stringify(o4);
    JSON.parse(v33);
    return v33;
}
function f35(p36, p37, p38, p39) {
    f28 |= f28;
    n19 & p36;
    return arr17;
}
for (let i41 = 0; i41 < 100; i41++) {
    f28(s20);
}
for (let i44 = 0; i44 < 100; i44++) {
    let arr46 = f35(arr17, "-0", 1000, f35);
}
__probe("warm", f35, f28, o25, s20, n19, arr17);
f35(arr17, s20, n19, f6);
f28(n19, 958, 1000);
