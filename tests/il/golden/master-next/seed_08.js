// [builtin_object_instance]
var n1 = 16;
var arr3 = new Array(n1);
const f4 = Set;
var o5 = new f4();
// [do_while_loop]
let n9 = 0;
do {
    var f11 = function (p12, p13) {
        let n14 = 10;
        var n15 = n14;
        var n16 = 10;
        let n17 = n16;
        n15 += n17;
        n17 = ~p13;
        const n19 = p12 % n17;
        n17 = n19;
        n17 = ~n17;
        let n21 = ~n17;
        n15 = n21;
        const n22 = n15 + n17;
        return n22;
    };
    var f23 = function (p24, p25) {
        var f26 = () => {
        };
        var n28 = 10;
        let n29 = 10;
        let n30 = n29;
        n28 += n30;
        n30 = ~p25;
        n30 = p24 % n30;
        n30 = ~n30;
        let n34 = ~n30;
        n28 = n34;
        return n28 + n30;
    };
    let n36 = 7;
    const v37 = f11(n36, "-0");
    const arr39 = [v37, f23(n36, "-0")];
    var arr40 = arr39;
    var n41 = n9++;
} while (n9 < 0);
__probe("step", n9, o5, f4, arr3, n1);
// [builtin_object_instance]
const f44 = Map;
var o45 = new f44();
__probe("step", o45, f44, n9, o5, f4, arr3);
// [api_method_call]
let v46 = o5.clear();
__probe("step", v46, o45, f44, n9, o5, f4);
// [callback_property]
arr3.valueOf = f44;
__probe("step", v46, o45, f44, n9, o5, f4);
function f47(p48, p49, p50) {
    arr3 in p50;
    return f44;
}
function f52({prototype: p53, [f4]: {valueOf: {42: p54, 0: p55, [0]: p56} = arr3, ...p57} = o45, e: {toJSON: p58} = o45} = o5, p59) {
    var v60 = p54[42];
    return undefined;
}
for (let i61 = 0; i61 < 100; i61++) {
    f47("-0", "򄵵ÅMþ", o45);
}
for (let i64 = 0; i64 < 100; i64++) {
    const v66 = f52(o45, i64);
}
__probe("warm", f52, f47, v46, o45, f44, n9);
f52(o5, n1);
f47("򄵵ÅMþ", "򄵵ÅMþ", o45);
