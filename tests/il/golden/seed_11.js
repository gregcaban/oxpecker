// [builtin_function]
let f0 = Boolean;
// [bigint]
const big1 = 1024n;
// [null]
const v2 = null;
// [builtin_function]
let f4 = parseInt;
// [trivial_function]
var f5 = function () {
    return f4;
};
__probe("step", f5, f4, v2, big1, f0);
// [integer]
const n6 = 0x481;
__probe("step", n6, f5, f4, v2, big1, f0);
// [switch]
switch (f4) {
    case big1:
        var o8 = Reflect;
        var f9 = function (p10, p11, p12, p13) {
            __probe("step", p13, p12, p11, p10, f9, o8);
            var b14 = o8.set(p10, p11, p12, p13);
            return b14;
        };
        var f15 = function (p16, p17, p18) {
            __probe("step", p18, p17, p16, f15, f9, o8);
            return o8.construct(p16, p17, p18);
        };
        var f20 = function (p21, p22) {
            __probe("step", p22, p21, f20, f15, f9, o8);
            var b23 = o8.has(p21, p22);
            return b23;
        };
        var f24 = function (p25, p26) {
            __probe("step", p26, p25, f24, f20, f15, f9);
            var b27 = o8.deleteProperty(p25, p26);
            return b27;
        };
        var f28 = function (p29) {
            __probe("step", p29, f28, f24, f20, f15, f9);
            return o8.preventExtensions(p29);
        };
        var o31 = {
            Set: f9,
            construct: f15,
            has: f20,
            deleteProperty: f24,
            preventExtensions: f28,
        };
        var f32 = Proxy;
        const o33 = new f32(o8, o31);
        var o34 = o33;
        try {
            let b35 = delete o34[0];
            var b36 = b35;
            let f37 = Symbol;
            var s38 = "'";
            f37(s38);
            const v40 = o34[0];
            var v41 = v40;
            let b42 = s38 in o34;
            var b43 = b42;
        } catch (e44) {
            __probe("catch", e44, o34, o33, f32, o31, f28);
        }
        o31[3] = f9;
        break;
    case f4:
        var n45 = f4 >>> f5;
        var o47 = new WeakMap();
        let s48 = "delete";
        o47[s48](o47);
        break;
}
__probe("step", n6, f5, f4, v2, big1, f0);
function f50(p51, p52) {
    var n53 = 0;
    var n54 = n53;
    return f0;
}
for (let i55 = 0; i55 < 100; i55++) {
    let b60 = (i55 % 5) == 0;
    if (b60) {
        const o64 = new Date(8640000000000001.0);
        const o65 = o64;
        const n67 = 59;
        var n69 = o65.setMonth(0, n67);
        var s71 = o65.toDateString();
    }
    let f72 = WeakSet;
    const o73 = new f72();
    const f74 = f50(o73, 5);
}
__probe("end", f50, n6, f5, f4, v2, big1);
