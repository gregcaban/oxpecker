// [undefined]
let v0 = undefined;
// [builtin_object_instance]
let arr3 = new Array(16);
new Set();
// [do_while_loop]
let n9 = 0;
do {
    var f11 = function (p12, p13) {
        var n15 = 10;
        let n17 = 10;
        n15 += n17;
        n17 = ~p13;
        let n19 = p12 % n17;
        n17 = n19;
        let n20 = ~n17;
        n17 = n20;
        n15 = ~n17;
        var n22 = n15 + n17;
        return n22;
    };
    var f23 = function (p24, p25) {
        var f26 = () => {
        };
        let n27 = 10;
        var n28 = n27;
        let n29 = 10;
        let n30 = n29;
        n28 += n30;
        n30 = ~p25;
        n30 = p24 % n30;
        const n33 = ~n30;
        n30 = n33;
        let n34 = ~n30;
        n28 = n34;
        const n35 = n28 + n30;
        return n35;
    };
    var v37 = f11(7, "-0");
    var v38 = f23(7, "-0");
    let arr39 = [v37, v38];
    var arr40 = arr39;
    let n41 = n9++;
} while ((() => {
    var n42 = 0;
    return n9 < n42;
})());
__probe("step", n9, arr3, v0);
// [builtin_object_instance]
var o45 = new Map();
__probe("step", o45, n9, arr3, v0);
// [array_buffer]
var o48 = new ArrayBuffer(1);
var o49 = o48;
__probe("step", o49, o48, o45, n9, arr3, v0);
// [constructor_call]
var o50 = new Set(16, 1);
__probe("step", o50, o49, o48, o45, n9, arr3);
// [date_from_parts]
const o54 = new Date(1900, 1);
var o55 = o54;
__probe("step", o55, o54, o50, o49, o48, o45);
function f57(p58, p59, p60, ...p61) {
    let f62 = Promise;
    var o63 = f62.resolve(p61);
    const o64 = o63;
    var f65 = function (p66) {
        __probe("step", p66, f65, o64, o63, f62, p61);
        return p66;
    };
    let o67 = o64.then(f65);
    var o68 = o67;
    o48.toString = Set;
    var n69 = f65 ^ arr3;
    var o70 = o63.finally(Date);
    o63.valueOf = Map;
    return Date;
}
function f71(p72, p73 = Set) {
    const arr74 = [, ...p72, ..."򄵵ÅMþ", o45, ...p72];
    var arr75 = arr74;
    var n76 = p72 >> v0;
    return arr74;
}
for (let i77 = 0; i77 < 10; i77++) {
    const f79 = f57("-0", 1, "-0");
}
for (let i80 = 0; i80 < 100; i80++) {
    let arr82 = [];
    f71(arr82, false);
}
__probe("warm", f71, f57, o55, o54, o50, o49);
// [array]
const arr84 = [false];
f71(arr84);
f57("-0", 0, "򄵵ÅMþ", o54, f71);
__probe("end", arr84, f71, f57, o55, o54, o50);
