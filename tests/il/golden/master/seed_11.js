// [builtin_function]
var f0 = Boolean;
// [null]
const v2 = null;
// [trivial_function]
var f5 = function () {
    return parseInt;
};
__probe("step", f5, v2, f0);
// [switch]
switch (parseInt) {
    case 1024n:
        var o9 = new WeakMap();
        var o12 = new Proxy(o9, { Set: WeakMap, preventExtensions: WeakMap });
        var v13 = o12[Proxy];
        break;
    case parseInt:
        break;
        break;
}
__probe("step", f5, v2, f0);
function f14(p15, p16, p17) {
    var o19 = new Date();
    o19[p17] *= 0b1101100011001000;
    const n20 = 0;
    var n21 = n20;
    return 1024n;
}
for (let i22 = 0; i22 < 100; i22++) {
    var n24 = 10;
    let b25 = i22 == n24;
    if (b25) {
        break;
    }
    var s27 = "-0";
    f14(f14, s27, s27);
}
__probe("end", f14, f5, v2, f0);
