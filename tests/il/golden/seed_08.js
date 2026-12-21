// [builtin_object_instance]
let n1 = 16;
var arr3 = new Array(n1);
var o5 = new Set();
// [string]
const s6 = "-0";
// [boolean]
let b8 = true;
// [conditional_throw]
if (!b8) {
    throw Set;
}
__probe("step", b8, s6, o5, arr3, n1);
// [computed_property_removal]
const b10 = delete o5[arr3];
__probe("step", b10, b8, s6, o5, arr3, n1);
// [property_assignment]
arr3.n = n1;
__probe("step", b10, b8, s6, o5, arr3, n1);
// [builtin_object_instance]
var o12 = new Map();
function f13(p14, p15 = "򄵵ÅMþ", {e: p16 = Set} = o12, p17) {
    var o19 = {
        __proto__: arr3,
        m() {
            super.length &&= p16;
        },
    };
    let s20 = "m";
    const v21 = o19[s20]();
    let n25 = 0;
    let n27 = 1000;
    const n28 = Date.UTC(99, 0, n25, 1000, n27);
    var o29 = new Date(n28);
    var v30 = o29;
    const n31 = 11;
    var n32 = v30.setUTCMonth(n31);
    var n33 = n32;
    var n35 = v30.getUTCDay();
    var n37 = 0;
    do {
        new Date(Date, 0);
        var n40 = 0b11011110111;
        n37++;
    } while ((() => {
        const n42 = 8;
    return n37 < n42;
})());
    v30 %= v30;
    99 <= n35;
    return b10;
}
function f45(p46, p47) {
    var f48 = function () {
        return b10;
    };
    return "򄵵ÅMþ";
}
for (let i49 = 0; i49 < 100; i49++) {
    const b51 = f13(arr3, "򄵵ÅMþ", o5, f45);
}
for (let i52 = 0; i52 < 10; i52++) {
    f45(undefined, arr3);
}
__probe("warm", f45, f13, o12, b10, b8, s6);
// [array]
let arr55 = [Map, "򄵵ÅMþ", s6, f13, o12];
f45(Map, arr55);
f13(arr55, s6, arr55, f45);
__probe("end", arr55, f45, f13, o12, b10, b8);
