// [bigint]
var big0 = 17n;
// [symbol]
let v3 = Symbol("'");
// [null]
Symbol.for("1");
var v8 = Symbol.hasInstance;
const v9 = null;
// [integer]
const n10 = 0b11111111111111111111111111111111;
__probe("step", n10, v9, v8, v3, big0);
// [number_computation]
var n12 = 4;
var n13 = Math.pow(n12, n12);
!(~Symbol);
var b16 = !n13;
var n17 = ~n12;
__probe("step", n17, b16, n13, n12, n10, v9);
// [string_concat_chain]
var n18 = "'" | b16;
var s20 = "a";
for (let i21 = 0; i21 < 6; i21++) {
    s20 += "b";
}
var f24 = Number;
let n25 = f24(s20);
__probe("step", n25, f24, s20, n18, n17, b16);
function f26(p27, p28, ...p29) {
    256 + 256;
    var v34 = Math[4];
    var o36 = {
        __proto__: Math,
        m() {
            super.value ||= n25;
        },
    };
    let s37 = "m";
    o36[s37]();
    Math[-2] = v9;
    let f39 = Symbol;
    var v40 = f39.Iterator;
    var f41 = function (p42, p43) {
        let n45 = 3;
        var n47 = 1000;
        n45 = n47 / p43;
        let n49 = 0;
        n47 = p43 | n49;
        var n52 = n47 ** 2;
        n45 = n52;
        let n53 = n45 + n47;
        return n53;
    };
    var f54 = function (p55, p56) {
        var v59 = arguments[0];
        const n60 = 3;
        let n61 = n60;
        var n63 = 1000;
        let n64 = n63 / p56;
        n61 = n64;
        n63 = p56 | 0;
        let n68 = n63 ** 2;
        n61 = n68;
        var n69 = n61 + n63;
        return n69;
    };
    const n70 = 3;
    let n71 = f41(n70, p27);
    let n72 = f54(n70, p27);
    let arr73 = [n71, n72];
    var arr74 = arr73;
    return v3;
}
function f75({value: p76} = Math, p77) {
    Math[9] = Symbol;
    return "'";
}
for (let i78 = 0; i78 < 100; i78++) {
    f26(n12, n18, Math, Math);
}
for (let i81 = 0; i81 < 10; i81++) {
    var s83 = f75(Math, "1");
}
__probe("warm", f75, f26, n25, f24, s20, n18);
f75(Math, Symbol);
f26(n10, n12, v8, Math, Math);
