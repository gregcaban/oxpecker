// [bigint]
let big0 = 255n;
// [builtin_object_instance]
const f1 = WeakMap;
var o2 = new f1();
// [boolean]
const b3 = true;
// [uri_coding]
let s4 = "a%20b%2";
try {
    var s7 = unescape(s4);
} catch (e8) {
    __probe("catch", e8, s4, b3, o2, f1, big0);
}
__probe("step", s4, b3, o2, f1, big0);
// [reassignment]
var b9 = b3;
b9 = b3;
__probe("step", b9, s4, b3, o2, f1, big0);
// [regexp_tree]
var o10 = /a/u;
// [string_replace]
let o12 = /(?!.\u{10FFFF}\u{41}{0}?(?=b\D))\u00E9.\uD800/gmu;
var s13 = "xéa\ud800é\n\ud800";
var f14 = function (p15, p16, p17, p18) {
    __probe("step", p18, p17, p16, p15, f14, s13);
    return p15;
};
let s19 = s13.replaceAll(o12, f14);
var s20 = s19;
__probe("step", s20, s19, f14, s13, o12, o10);
// [binary]
var o21 = o12 || o2;
__probe("step", o21, s20, s19, f14, s13, o12);
// [reassignment]
s20 = s19;
__probe("step", o21, s20, s19, f14, s13, o12);
// [callback_property]
o2.toString = f1;
__probe("step", o21, s20, s19, f14, s13, o12);
// [property_update]
o10.x ^= 0b100010011010;
__probe("step", o21, s20, s19, f14, s13, o12);
function f23(p24, p25 = f1, p26) {
    var o27 = { get: f1, Set: f14, isExtensible: f14 };
    const f28 = Proxy;
    const o29 = new f28(o12, o27);
    s20.trimEnd();
    const n34 = 1073741824;
    let n35 = Math.pow(n34, 64);
    const n36 = Math.round(n35);
    o10 >>> 64;
    var n38 = n36 * 64;
    -64;
    var n40 = n38 * n36;
    var n41 = 64 & o10;
    Math["a\na0a"] = n41;
    return n41;
}
function f42(p43, p44, p45, p46) {
    var s47 = "\n";
    var o48 = /a/gu;
    b9 &&= b3;
    return "a\na0a";
}
for (let i49 = 0; i49 < 100; i49++) {
    var arr51 = [i49];
    var n52 = f23(arr51, f23, s20);
}
for (let i53 = 0; i53 < 10; i53++) {
    f42(i53, f42, o21, i53);
}
__probe("warm", f42, f23, o21, s20, s19, f14);
f42(0b100010011010, f23, o10, 0b100010011010);
f23(o21, f14, s20);
