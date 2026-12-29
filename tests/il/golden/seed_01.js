// [symbol]
let f0 = Symbol;
let s1 = "length";
// [array]
f0(s1);
var arr3 = [];
// [integer]
const n4 = 9007199254740991;
// [builtin_object_instance]
let f5 = Date;
var o6 = new f5();
// [integer]
var n7 = 934;
__probe("step", n7, o6, f5, n4, arr3, s1);
// [unary]
let n8 = n7;
n8--;
__probe("step", n8, n7, o6, f5, n4, arr3);
// [regexp_exec_loop]
var o12 = /(?<=\S|(?!\u0130\s.(?!\wb)|\S|\S+\S(?!(?:)|\w(?:).\$)1))|a{2,}[^\u0000-\u007F\-[\d]\u2028[\s$\D\S]|[\uD800-\uDFFF\-K\D]/giy;
var s14 = "x";
var arr15 = [];
var arr16 = arr15;
for (let i17 = 0; i17 < 5; i17++) {
    arr16.push(o12.exec(s14)?.[0], o12.lastIndex);
    o12.lastIndex = Infinity;
}
__probe("step", arr16, arr15, s14, o12, n8, n7);
// [integer]
arr15[42];
let n24 = 0b11111111111111111111111111111110;
__probe("step", n24, arr16, arr15, s14, o12, n8);
// [simple_for_loop]
for (var i26 = 0; (() => {
    var b28 = i26 < 9;
    return b28;
})(); i26++) {
}
__probe("step", n24, arr16, arr15, s14, o12, n8);
var s33 = f5();
function f34(p35, p36, ...p37) {
    var f38 = function (p39) {
        var n40 = 0x10000;
        let n41 = n40;
        var n42 = 1;
        var n43 = n41 + n42;
        let n44 = 0;
        let n45 = n43 | n44;
        n41 = n45;
        var n47 = n41 | 0;
        var n49 = n41 >>> 0;
        var n51 = n41 | 0;
        const b52 = n41 === n51;
        const arr53 = [n41, n47, n49, b52];
        return arr53;
    };
    var n55 = 0.5;
    var arr58 = f38(n55);
    const arr59 = arr58;
    return "x" >> arr16;
}
for (let i61 = 0; i61 < 100; i61++) {
    let n63 = f34(s33, arr16);
}
__probe("warm", f34, s33, n24, arr16, arr15, s14);
// [builtin_object_instance]
const n64 = 12;
let arr66 = new Array(n64);
__probe("step", arr66, n64, f34, s33, n24, arr16);
// [date_from_parts]
const f67 = Date;
let n69 = 1;
let n70 = 31;
var n71 = 0;
const n72 = 60;
const n73 = 0;
const n74 = 0;
var o75 = new f67(1900, n69, n70, n71, n72, n73, n74);
var o76 = o75;
__probe("step", o76, o75, n74, n73, n72, n71);
// [element_assignment]
arr66[9] = s1;
__probe("step", o76, o75, n74, n73, n72, n71);
// [proxy_operations]
var f78 = function (p79, p80) {
    __probe("step", p80, p79, f78, o76, o75, n74);
    return Reflect.deleteProperty(p79, p80);
};
var f82 = function (p83, p84, p85) {
    __probe("step", p85, p84, p83, f82, f78, o76);
    var v86 = Reflect.get(p83, p84, p85);
    return v86;
};
var f87 = function (p88, p89, p90) {
    __probe("step", p90, p89, p88, f87, f82, f78);
    let o91 = Reflect.construct(p88, p89, p90);
    return o91;
};
var f92 = function (p93, p94) {
    __probe("step", p94, p93, f92, f87, f82, f78);
    return Reflect.setPrototypeOf(p93, p94);
};
var f96 = function (p97, p98, p99) {
    __probe("step", p99, p98, p97, f96, f92, f87);
    let v100 = Reflect.apply(p97, p98, p99);
    return v100;
};
var o101 = {
    deleteProperty: f78,
    get: f82,
    construct: f87,
    setPrototypeOf: f92,
    apply: f96,
};
let f102 = Proxy;
var v104 = f102["revocable"](o75, o101);
let v105 = v104;
let v106 = v105.proxy;
let v107 = v106;
const v108 = v105.revoke;
let v109 = v108();
try {
    var b110 = delete v107["revocable"];
    let b111 = b110;
    v107[3] = n7;
    const b112 = "x" in v107;
    let b113 = b112;
    let b115 = "revocable" in v107;
} catch (e116) {
    __probe("catch", e116, v109, v108, v107, v106, v105);
}
__probe("step", v109, v108, v107, v106, v105, v104);
// [compare]
const b117 = arr66 === Reflect;
__probe("step", b117, v109, v108, v107, v106, v105);
var n118 = f34("x", arr3, arr3, arr16, arr16);
__probe("changed", n118, b117, v109, v108, v107, v106);
