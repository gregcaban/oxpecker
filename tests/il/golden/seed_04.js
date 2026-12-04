// [undefined]
var v1 = undefined;
// [binary]
const n2 = v1 ** 0.5;
__probe("step", n2, v1);
// [chained_reassignments]
let n3 = 0.5;
__probe("step", n3, n2, v1);
// [binary]
v1 | 0.5;
var n5 = v1 - n2;
__probe("step", n5, n3, n2, v1);
// [builtin_object_instance]
let n6 = 7;
var f7 = Array;
var arr8 = new f7(n6);
// [element_retrieval]
const v9 = arr8[7];
__probe("step", v9, arr8, f7, n6, n5, n3);
function f10(p11, p12, p13, p14) {
    var n16 = 0;
    do {
        let o18 = Math;
        const n19 = 255;
        var n21 = o18 >> n16;
        const n22 = o18.trunc(n16);
        n3 + n16;
        n19 >>> n3;
        n16++;
    } while ((() => {
        const n26 = 5;
        var b27 = n16 < n26;
    return b27;
})());
    var f28 = function () {
        return n2;
    };
    var s29 = "123456789012345678901234567890";
    let n30 = 21;
    try {
        let s32 = n3.toExponential(n30);
    } catch (e33) {
        __probe("catch", e33, n30, s29, f28, n16, p14);
    }
    let f34 = BigInt64Array;
    new f34(60);
    p14.n = 0.5;
    const v37 = v9?.c;
    return f34;
}
function f38(p39, p40, p41) {
    var n42 = 256;
    let o44 = { a: n42 };
    var f45 = function (p46) {
        var v47 = p46.a;
        const n48 = 1;
        const v49 = v47 + n48;
        return v49;
    };
    var v51 = [];
    for (let i52 = 0; i52 < 3; i52++) {
        const v54 = f45(o44);
        v51.push(v54);
    }
    var o56 = { a: f7 };
    let f57 = Object;
    var o58 = f57.setPrototypeOf(o44, o56);
    const b59 = delete o44.a;
    let v60 = f45(o44);
    const n61 = v51.push(v60);
    v51 = p41;
    return f10;
}
for (let i62 = 0; i62 < 10; i62++) {
    f10(n3, "ÃÆÌ򻹏ãd", 0.5, arr8);
}
for (let i66 = 0; i66 < 100; i66++) {
    f38([v9], n6, i66);
}
__probe("warm", f38, f10, v9, arr8, f7, n6);
let f70 = f38(arr8, n3, arr8);
// [string]
var s71 = "";
var f72 = f10(f10, s71, f7, arr8);
__probe("end", f72, s71, f70, f38, f10, v9);
