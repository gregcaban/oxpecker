// [undefined]
const v0 = undefined;
// [builtin_object_instance]
let n1 = 16;
var f2 = Array;
let arr3 = new f2(n1);
var f4 = Set;
var o5 = new f4();
// [complex_for_loop]
for (var [i10, i11] = (() => {
    var n8 = 0;
    return [n8, 6];
})(); i10 < i11; i10++, i11--) {
}
__probe("step", o5, f4, arr3, f2, n1, v0);
// [while_loop]
let n21 = 0;
while ((() => {
    var b23 = n21 < 4;
    return b23;
})()) {
    -0x40;
    let n27 = n21++;
}
__probe("step", n21, o5, f4, arr3, f2, n1);
function f28(p29, p30, p31) {
    let f32 = parseFloat;
    let n33 = f32(p30);
    new Map();
    return "򄵵ÅMþ";
}
function f36(p37, p38, p39, p40) {
    let o41 = Reflect;
    const arr43 = [p37, 0, n1];
    var v44 = o41.apply(f4, p37, arr43);
    let v45 = v44;
    return arr3;
}
for (let i46 = 0; i46 < 100; i46++) {
    f28(0, "򄵵ÅMþ", "򄵵ÅMþ");
}
for (let i49 = 0; i49 < 100; i49++) {
    f36(o5, 0, 0, f36);
}
__probe("warm", f36, f28, n21, o5, f4, arr3);
var arr52 = f36(arr3, 0, n21, f36);
const s53 = f28(o5, "-0", "-0");
__probe("end", s53, arr52, f36, f28, n21, o5);
