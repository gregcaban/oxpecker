// [array]
const arr0 = [];
// [string]
let s1 = "􋉒򹞜µ¹z";
__probe("step", s1, arr0);
// [array]
var arr3 = [];
__probe("step", arr3, s1, arr0);
// [typed_array]
const f4 = Int8Array;
var o6 = new f4(32);
__probe("step", o6, f4, arr3, s1, arr0);
function f7(p8, p9, p10) {
    var o11 = /[\u0041-\u005A]/gi;
    let v12 = o11[0];
    var b13 = o6 != arr3;
    var o14 = b13 ? o6 : arr3;
    let o15 = Math;
    let n17 = 1000000000.0;
    const n18 = +v12;
    -255;
    const n20 = 0;
    var n21 = n20;
    return n20;
}
for (let i22 = 0; i22 < 10; i22++) {
    const n24 = 4;
    if (i22 == n24) {
    }
    const n27 = f7(32, arr3, f4);
}
__probe("end", f7, o6, f4, arr3, s1, arr0);
