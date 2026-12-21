// [bigint]
var big0 = 255n;
// [builtin_object_instance]
var o2 = new WeakMap();
// [boolean]
let b3 = true;
// [uri_coding]
try {
    var s7 = unescape("a%20b%2");
} catch (e8) {
    __probe("catch", e8, b3, o2, big0);
}
__probe("step", b3, o2, big0);
// [reassignment]
var b9 = b3;
b9 = b3;
__probe("step", b9, b3, o2, big0);
// [regexp_tree]
const o10 = /a/u;
// [string_split]
var arr13 = ("a\na0a").split(o10, 10);
var arr14 = arr13;
__probe("step", arr14, arr13, o10, b9, b3, o2);
// [binary]
var n15 = 10 ** o2;
__probe("step", n15, arr14, arr13, o10, b9, b3);
function f16(p17, p18, p19 = 10, p20) {
    let f21 = Set;
    var o22 = new f21();
    let n24 = 0;
    do {
        let n26 = n24++;
    } while ((() => {
        let b28 = n24 < 2;
    return b28;
})());
    delete o22[1];
    let arr30 = [p20, p18];
    return 10;
}
function f31(p32, p33, p34 = b3, p35) {
    p34.toString = WeakMap;
    arr13.x >>>= n15;
    return p33;
}
for (let i36 = 0; i36 < 100; i36++) {
    var n38 = f16(n15, i36, 10, "a%20b%2");
}
for (let i39 = 0; i39 < 10; i39++) {
    var s41 = f31(o2, "a\na0a", arr14, "a\na0a");
}
__probe("warm", f31, f16, n15, arr14, arr13, o10);
f31(arr14, "a\na0a", big0, "a\na0a");
var n43 = f16(n15, 10, 10, "a\na0a");
__probe("end", n43, f31, f16, n15, arr14, arr13);
