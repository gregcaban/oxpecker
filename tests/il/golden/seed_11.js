// [null]
const v2 = null;
// [integer]
let n3 = 0b1101100011001000;
__probe("step", n3, v2);
// [update]
var v6 = v2;
v6 ??= v2;
__probe("step", v6, n3, v2);
// [compare]
const b7 = parseInt > Boolean;
__probe("step", b7, v6, n3, v2);
function f8(p9, p10) {
    p10[2] -= n3;
    const b12 = Boolean?.(p9);
    const n13 = 0;
    var n14 = n13;
    return p10;
}
for (let i15 = 0; i15 < 100; i15++) {
    if (i15 == 39) {
    }
    const arr21 = f8(39, [f8, 39, parseInt, Boolean, 1024n]);
}
__probe("end", f8, b7, v6, n3, v2);
