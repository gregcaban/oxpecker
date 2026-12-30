// [null]
const v2 = null;
// [integer]
let n3 = 0b1101100011001000;
// [trivial_function]
var f5 = function () {
    return parseInt;
};
__probe("step", f5, n3, v2);
// [switch]
switch (v2) {
    case parseInt:
}
__probe("step", f5, n3, v2);
// [array]
const arr7 = [n3];
__probe("step", arr7, f5, n3, v2);
function f8(p9, p10) {
    var n13 = 0;
    return 3;
}
for (let i14 = 0; i14 < 100; i14++) {
    var n16 = 19;
    if (i14 == n16) {
    }
    const n19 = f8(n3, arr7);
}
__probe("end", f8, arr7, f5, n3, v2);
