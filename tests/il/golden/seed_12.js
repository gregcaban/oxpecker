// [builtin_object_instance]
var o1 = new Object();
// [builtin_function]
var f3 = parseFloat;
// [boolean]
let b5 = false;
__probe("step", b5, f3, o1);
// [update]
var n7 = 0o400000000000000000;
n7 ^= 0o400000000000000000;
__probe("step", n7, b5, f3, o1);
// [symbol]
const f8 = Symbol;
var s9 = "\"";
f8(s9);
__probe("step", s9, f8, n7, b5, f3, o1);
function f11(p12, p13, p14) {
    var o16 = {
        __proto__: o1,
        m() {
            super.b >>= 2.2250738585072014e-308;
        },
    };
    let v18 = o16["m"]();
    var n19 = f8 & 2.2250738585072014e-308;
    try {
    } finally {
        var f20 = function (p21, p22, ...p23) {
            var n28 = ~16;
            Math.min(3, o1);
            let n30 = Math.abs(1000000000.0);
            let n31 = +o1;
            var n32 = 16 + 1000000000.0;
            n19 || n19;
            return Object;
        };
        f20(p12, b5, f20);
        var n36 = parseInt(o1);
    }
    p13.has &= n19;
    let n37 = 0;
    var n38 = n37;
    return n37;
}
for (let i39 = 0; i39 < 10; i39++) {
    var n42 = i39 % 10;
    let b44 = n42 == 0;
    if (b44) {
        o1.__proto__;
        const n47 = 9007199254740991;
        let n48 = 2147483648;
        let n50 = n47 / -n48;
        const o51 = J;
        var s53 = o51.typeOf(n50);
        const v54 = o51.echo(n50);
        var v55 = v54;
        var n56 = n7--;
    }
    let n57 = f11("ã\u0015\u0007", o1, i39);
}
__probe("end", f11, s9, f8, n7, b5, f3);
