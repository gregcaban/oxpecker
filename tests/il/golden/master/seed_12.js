// [builtin_object_instance]
const o1 = new Object();
// [builtin_function]
var f3 = parseFloat;
// [boolean]
var b5 = false;
// [string]
let s6 = "ã\u0015\u0007";
__probe("step", s6, b5, f3, o1);
// [update]
var n7 = 0o400000000000000000;
n7 ^= 0o400000000000000000;
__probe("step", n7, s6, b5, f3, o1);
// [trivial_function]
var f8 = function () {
    return b5;
};
__probe("step", f8, n7, s6, b5, f3, o1);
function f9(p10, p11, p12, p13) {
    let n14 = s6 & f3;
    let n16 = 0;
    while ((() => {
        let b18 = n16 < 5;
    return b18;
})()) {
        var f20 = function (p21, p22, ...p23) {
            let b24 = delete p23.length;
            var n25 = f3(s6);
            return p12;
        };
        f20(2.2250738585072014e-308, f20);
        [1, 9, 256, 7, 3, 2147483648, 1, 7];
        n16++;
    }
    var n29 = 0;
    var n30 = n29;
    return b5;
}
for (let i31 = 0; i31 < 10; i31++) {
    let n33 = 7;
    if (i31 == n33) {
        let f36 = Float32Array;
        const n37 = 37;
        var o38 = new f36(n37);
        (b5 ? s6 : s6) + s6;
        let s41 = typeof n7;
        s41 === "bigint";
    }
    f9(s6, s6, f3, s6);
}
__probe("end", f9, f8, n7, s6, b5, f3);
