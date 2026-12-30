// [bigint]
const big1 = 1024n;
// [null]
const v2 = null;
// [integer]
let n3 = 0b1101100011001000;
// [builtin_function]
const f4 = parseInt;
// [trivial_function]
var f5 = function () {
    return f4;
};
__probe("step", f5, f4, n3, v2, big1);
// [switch]
switch (v2) {
    case f4:
}
__probe("step", f5, f4, n3, v2, big1);
var arr7 = [n3];
function f8(p9, p10) {
    if (f4 === p10) {
    } else {
        var o22 = {
            __proto__: p10,
            d(p16, p17) {
                var b21 = typeof v2 === "boolean";
                return n3;
            },
        };
        var f23 = function () {
            return big1;
        };
    }
    var n26 = 0;
    return f5;
}
for (let i27 = 0; i27 < 10; i27++) {
    const n29 = 7;
    if (i27 == n29) {
        arr7[-2];
        const n34 = 2147483648;
        let n36 = 65536 >> 65536;
        var n37 = Math.pow(n36, n34);
        var n38 = Math.pow(n37, 65536);
        let b39 = !n38;
        Math.imul(n38, Math.min(65536, n37));
        !b39;
        for (let i43 = 0; i43 < 76; i43++) {
            Math[1];
            f8 = f5;
        }
    }
    let v46 = f8(big1, f4, n29);
}
__probe("end", f8, arr7, f5, f4, n3, v2);
