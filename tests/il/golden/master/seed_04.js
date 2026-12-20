// [float]
let n0 = 0.5;
// [undefined]
var v1 = undefined;
v1 ** n0;
__probe("step", v1, n0);
// [chained_reassignments]
let n3 = n0;
__probe("step", n3, v1, n0);
// [binary]
let n4 = v1 | n0;
__probe("step", n4, n3, v1, n0);
// [trivial_function]
var v5 = n4 || v1;
var f6 = function () {
    return n4;
};
__probe("step", f6, v5, n4, n3, v1, n0);
// [builtin_object_instance]
var f7 = Date;
var o8 = new f7();
// [method_call]
let n9 = o8.getFullYear();
__probe("step", n9, o8, f7, f6, v5, n4);
// [reassignment]
n3 = n0;
__probe("step", n9, o8, f7, f6, v5, n4);
function f10(p11, p12) {
    var n14 = 0;
    do {
        const n17 = 255;
        Math >> n14;
        var n20 = Math.trunc(n14);
        const n21 = n3 + n14;
        var n22 = n17 >>> n3;
        n14++;
    } while ((() => {
        const n24 = 5;
        let b25 = n14 < n24;
    return b25;
})());
    const n27 = 9;
    var o28 = new BigInt64Array(n27);
    var o30 = {
        __proto__: o8,
        m() {
            super.get = n4;
        },
    };
    const v32 = o30["m"]();
    let n34 = 60;
    var o35 = new BigInt64Array(n34);
    o28.n = v1;
    const b36 = delete p11.has;
    return o35;
}
function f37(p38, p39) {
    return n3;
}
for (let i41 = 0; i41 < 100; i41++) {
    f10(v1, o8);
}
for (let i44 = 0; i44 < 10; i44++) {
    f37(f6, f6);
}
__probe("warm", f37, f10, n9, o8, f7, f6);
f37(f37, f6);
var o48 = f10(v5, o8);
__probe("end", o48, f37, f10, n9, o8, f7);
