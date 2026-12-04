// [builtin_object_instance]
var f0 = Object;
var o1 = new f0();
// [integer]
var n2 = 0o400000000000000000;
// [builtin_function]
let f3 = parseFloat;
// [boolean]
let b5 = false;
__probe("step", b5, f3, n2, o1, f0);
// [update]
var n7 = n2;
n7 ^= n2;
__probe("step", n7, b5, f3, n2, o1, f0);
// [symbol]
let s9 = "\"";
let v10 = Symbol(s9);
__probe("step", v10, s9, n7, b5, f3, n2);
function f11(p12, p13, p14) {
    var o16 = {
        __proto__: o1,
        m() {
            super.b >>= 2.2250738585072014e-308;
        },
    };
    var s17 = "m";
    o16[s17]();
    var n19 = Symbol & 2.2250738585072014e-308;
    try {
    } finally {
        var f20 = function (p21, p22, ...p23) {
            var n25 = 16;
            let n27 = 1000000000.0;
            ~n25;
            let n29 = Math.min(3, o1);
            const n30 = Math.abs(n27);
            var n31 = +o1;
            n25 + n27;
            n19 || n19;
            return f0;
        };
        let f34 = f20(p12, b5, f20);
        parseInt(o1);
    }
    p13.has &= n19;
    var n38 = 0;
    return 0;
}
for (let i39 = 0; i39 < 10; i39++) {
    var n42 = i39 % 10;
    let b44 = n42 == 0;
    if (b44) {
        let v46 = o1.__proto__;
        var o47 = J;
        const s49 = o47.typeOf(10);
    }
    f11(s9, o1, 10);
}
__probe("end", f11, v10, s9, n7, b5, f3);
