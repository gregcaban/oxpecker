// [builtin_object_instance]
new WeakMap();
// [boolean]
var b3 = true;
// [string_text]
var s5 = ("é").concat(WeakMap);
var s6 = s5;
__probe("step", s6, s5, b3);
// [object_hierarchy]
var o7 = {};
var o8 = {};
var o9 = {};
var o10 = {};
o7.g = s5;
o8.g = b3;
o8.x = o10;
o9.g = s5;
o9.x = s5;
o9.c = s6;
o10.g = s5;
o10.x = o9;
o10.b = s6;
__probe("step", o10, o9, o8, o7, s6, s5);
// [number_computation]
var n13 = 8;
var n14 = n13 ^ WeakMap;
let v15 = 9007199254740992 + WeakMap;
var n16 = Math.pow(WeakMap, WeakMap);
var n17 = Math.abs(n13);
__probe("step", n16, v15, n14, n13, o10, o9);
// [typed_array]
const o21 = new Uint8Array(7);
__probe("step", o21, n17, n16, v15, n14, n13);
// [java_collections]
const o24 = J.map();
var v26 = J.get(o24, "k");
var s27 = J.typeOf(v26);
const s28 = s27;
__probe("step", s28, s27, v26, o24, o21, n17);
// [while_loop]
var n30 = 0;
while ((() => {
    const b32 = n30 < 0;
    return b32;
})()) {
    const arr34 = [n14, v15, Math, o21, o8];
    let s35 = "keys";
    o21[s35]();
    var n37 = n30++;
}
__probe("step", n30, s28, s27, v26, o24, o21);
function f38(p39, p40) {
    v26[0];
    Object.defineProperty(o8, "x", { configurable: true, enumerable: true, set: Uint8Array });
    return o9;
}
function f42(p43, p44, p45, ...p46) {
    p46 = n30;
    n14.toPrecision(9);
    var f49 = function (p50, p51) {
        const o52 = arguments;
        v26[n14] = WeakMap;
        var o53 = Math;
        var n54 = 65536;
        var n56 = -9007199254740992.0;
        return o21;
    };
    const o57 = f49(v26, s27, s27, p46, n14);
    var f58 = function (p59, p60) {
        "use strict";
        return p43;
    };
    f58(o21, [WeakMap]);
    if (b3) {
        const n64 = 0x100000000;
    }
    return o21;
}
for (let i65 = 0; i65 < 10; i65++) {
    f38(i65, Uint8Array);
}
for (let i68 = 0; i68 < 10; i68++) {
    const o71 = f42(n17, n16, f42, []);
}
__probe("warm", f42, f38, n30, s28, s27, v26);
// [array]
let arr72 = [];
f42(Math, 9007199254740992, Uint8Array, arr72);
f38(0b10000000000000000000000000000000, o7);
__probe("end", arr72, f42, f38, n30, s28, s27);
