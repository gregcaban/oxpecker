// [string]
var arr0 = [];
let s1 = "􋉒򹞜µ¹z";
__probe("step", s1, arr0);
// [array]
var arr3 = [];
__probe("step", arr3, s1, arr0);
// [typed_array]
let o6 = new Int8Array(32);
__probe("step", o6, arr3, s1, arr0);
function f7(p8, p9, p10 = Int8Array) {
    let arr11 = [1.0, 2.2250738585072014e-308, 1000000.0, 1000.0, 1e-15, 2.0, 1000000.0, 1000.0];
    p10 |= p10;
    let o12 = /\u{1F600}/g;
    let n14 = 0;
    var n15 = n14;
    return arr0;
}
for (let i16 = 0; i16 < 10; i16++) {
    const n18 = 4;
    let b19 = i16 == n18;
    if (b19) {
        var f21 = (p22, p23 = Int8Array, ...p24) => {
            return s1;
        };
        var o26 = {};
        const f27 = Proxy;
        const o28 = new f27(arr3, o26);
        var o29 = o28;
        try {
            o29[2] = n18;
            let v32 = Symbol.for("true");
            var b33 = v32 in o29;
            var b34 = b33;
            o29[v32] = 0x6708;
        } catch (e35) {
            __probe("catch", e35, o29, o28, f27, o26, f21);
        }
    }
    f7(f7, arr3, f7);
}
__probe("end", f7, o6, arr3, s1, arr0);
