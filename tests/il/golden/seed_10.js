// [array]
let arr0 = [];
// [integer]
var n2 = 0x6708;
__probe("step", n2, arr0);
// [array]
const arr3 = [];
__probe("step", arr3, n2, arr0);
// [typed_array]
new Int8Array(32);
__probe("step", arr3, n2, arr0);
function f7(p8, p9, p10 = Int8Array) {
    /\n/m;
    var f13 = function (p14) {
        let n16 = 0o20000000000;
        const n17 = 1;
        n16 = n16 << n17;
        let n19 = 0;
        let n20 = n16 | n19;
        var n21 = 0;
        var n22 = n16 >>> n21;
        var n23 = 0;
        var n24 = n16 | n23;
        return [n16, n20, n22, n16 === n24];
    };
    var n27 = 1;
    var n28 = 0.5;
    var s30 = "1";
    const arr31 = f13(2147483647);
    let arr32 = arr31;
    var o33 = Math;
    +64;
    ~(64 | 1);
    var n39 = 0;
    return p8;
}
for (let i40 = 0; i40 < 10; i40++) {
    let n42 = 10;
    var n43 = i40 % n42;
    let b45 = n43 == 0;
    if (b45) {
        arr3.prototype **= n42;
    }
    var v47 = f7(b45, arr0, f7);
}
__probe("end", f7, arr3, n2, arr0);
