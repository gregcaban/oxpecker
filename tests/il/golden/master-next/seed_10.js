[];
__probe("step");
// [array]
const arr3 = [];
__probe("step", arr3);
// [typed_array]
new Int8Array(32);
__probe("step", arr3);
function f7(p8, p9, p10 = Int8Array) {
    var n11 = 11;
    let arr13 = new Array(n11);
    const n14 = 0;
    var n15 = n14;
    return arr3;
}
for (let i16 = 0; i16 < 10; i16++) {
    var b19 = i16 == 4;
    if (b19) {
        const big21 = 4685n;
        arr3[4] = Int8Array;
        f7 = 32;
    }
    f7();
}
__probe("end", f7, arr3);
