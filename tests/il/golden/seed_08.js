// [undefined]
let v0 = undefined;
// [builtin_object_instance]
var n1 = 16;
var arr3 = new Array(n1);
const o5 = new Set();
// [string]
const s6 = "-0";
let s7 = "򄵵ÅMþ";
// [do_while_loop]
var n8 = 0;
let n9 = n8;
do {
    var f11 = function (p12, p13) {
        const n14 = 10;
        var n15 = n14;
        let n16 = 10;
        let n17 = n16;
        n15 += n17;
        const n18 = ~p13;
        n17 = n18;
        var n19 = p12 % n17;
        n17 = n19;
        n17 = ~n17;
        n15 = ~n17;
        return n15 + n17;
    };
    var f23 = function (p24, p25) {
        var f26 = () => {
        };
        var n27 = 10;
        var n28 = n27;
        let n30 = 10;
        n28 += n30;
        var n31 = ~p25;
        n30 = n31;
        n30 = p24 % n30;
        n30 = ~n30;
        n28 = ~n30;
        return n28 + n30;
    };
    var v37 = f11(7, s6);
    var v38 = f23(7, s6);
    var arr40 = [v37, v38];
    const n41 = n9++;
} while (n9 < 0);
__probe("step", n9, n8, s7, s6, o5, arr3);
// [builtin_object_instance]
var o45 = new Map();
__probe("step", o45, n9, n8, s7, s6, o5);
// [callback_property]
o5.clear();
arr3.valueOf = Map;
__probe("step", o45, n9, n8, s7, s6, o5);
function f47(p48, p49, p50) {
    let b51 = arr3 in p50;
    return Map;
}
function f52({prototype: p53, b: p54 = Set, e: {valueOf: p55 = s6} = o45} = o45, p56) {
    Map <= p55;
    return Set;
}
for (let i58 = 0; i58 < 10; i58++) {
    var f60 = f47(s6, s6, o45);
}
for (let i61 = 0; i61 < 10; i61++) {
    f52(o5, i61);
}
__probe("warm", f52, f47, o45, n9, n8, s7);
f52(o5, n8);
const f65 = f47(s7, s6, o45);
__probe("end", f65, f52, f47, o45, n9, n8);
