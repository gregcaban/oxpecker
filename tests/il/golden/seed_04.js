// [float]
let n0 = 0.5;
undefined ** n0;
__probe("step", n0);
// [chained_reassignments]
let n3 = n0;
__probe("step", n3, n0);
// [binary]
var n4 = undefined | n0;
__probe("step", n4, n3, n0);
const v5 = n4 || undefined;
__probe("step", v5, n4, n3, n0);
// [trivial_function]
var f6 = function () {
    return n4;
};
__probe("step", f6, v5, n4, n3, n0);
// [builtin_object_instance]
let f7 = Date;
let o8 = new f7();
var n9 = o8.getFullYear();
__probe("step", o8, f7, f6, v5, n4, n3);
// [reassignment]
n3 = n0;
__probe("step", n9, o8, f7, f6, v5, n4);
function f10({prototype: p11 = f6, x: p12, e: p13 = f6}, p14 = o8) {
    var o15 = /\{(?:(?<g1>.|\*.(?:)Z|K\uD800\p{sc=Cyrillic})\u2028)*/gmu;
    var f16 = Object;
    var f17 = function (p18, p19) {
        return p18;
    };
    const o22 = Map.groupBy([o15, n4], f17);
    const o23 = o22;
    var o25 = {
        __proto__: o23,
        m() {
            super.prototype ||= n0;
        },
    };
    const s26 = "m";
    o25[s26]();
    return o22;
}
function f28(p29, p30, p31, p32) {
    o8[p29] = n0;
    f6 = p30;
    let o33 = /a?/g;
    let o34 = new f10(o8);
    function f35(p36, p37, p38) {
        let big39 = 27223n;
        return p37;
    }
    f35("", n3, f6);
    const o43 = /[\W](?<!Z{2,3}?.{0,4}?|1(?<=[^\u00C0-\u00FF]\u{D800}c\uD800)\uD83D\uDE00([0-9]ab|(?:\1)\u{10FFFF}[\D\uD800-\uDFFF\D*]|\((?:\1)K)|^)/guy;
    const o44 = o43;
    const s46 = "  .-.0";
    const arr48 = [];
    for (let i49 = 0; i49 < 3; i49++) {
        const v51 = o44.exec(s46);
        var v52 = v51?.[0];
        var v53 = o44.lastIndex;
        arr48.push(v52, v53);
        o44.lastIndex = n3;
    }
    __probe("step", arr48, s46, o44, o43, f35, o34);
    return n3;
}
for (let i55 = 0; i55 < 100; i55++) {
    var o57 = f10(o8, o8);
}
for (let i58 = 0; i58 < 10; i58++) {
    f28(f6, o8, n9, f6);
}
__probe("warm", f28, f10, n9, o8, f7, f6);
f28(n3, f6, n3, f6);
f10(o8);
