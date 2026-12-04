// [undefined]
let v0 = undefined;
// [builtin_object_instance]
var n1 = 16;
let f2 = Array;
var arr3 = new f2(n1);
var f4 = Set;
var o5 = new f4();
// [string]
var s7 = "򄵵ÅMþ";
// [complex_for_loop]
for (var i10 = 0, i11 = 6; i10 < i11; i10++, i11--) {
}
__probe("step", s7, o5, f4, arr3, f2, n1);
// [while_loop]
const n20 = 0;
let n21 = n20;
while ((() => {
    var n22 = 4;
    return n21 < n22;
})()) {
    let n26 = -0x40;
    let n27 = n21++;
}
__probe("step", n21, n20, s7, o5, f4, arr3);
function f28(p29, p30, p31) {
    let n32 = 18;
    n20.toPrecision(n32);
    let o35 = new Map();
    return s7;
}
function f36(p37, p38, p39, p40) {
    const o42 = Promise.resolve(f28);
    let o43 = o42;
    var f44 = function (p45) {
        __probe("step", p45, f44, o43, o42, p40, p39);
        return p38;
    };
    let o47 = o43.then(f44);
    return f4;
}
for (let i49 = 0; i49 < 10; i49++) {
    var s51 = f28(s7, s7, "-0");
}
for (let i52 = 0; i52 < 100; i52++) {
    const f54 = f36(o5, n20, n20, f2);
}
__probe("warm", f36, f28, n21, n20, s7, o5);
f36(arr3, n21, n21, f36);
f28(n1, "-0", "-0");
