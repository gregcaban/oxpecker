// [integer]
var n0 = 4294967294;
// [symbol]
var f1 = Symbol;
const v2 = f1.toStringTag;
// [boolean]
let b3 = true;
// [string]
var s4 = "×Ö¸æQ9";
// [bigint]
let big5 = 65536n;
// [builtin_object_instance]
let f6 = WeakSet;
const o7 = new f6();
// [with_statement]
with (o7) {
    o7[f6] = s4;
}
__probe("step", o7, f6, big5, s4, b3, v2);
// [simple_for_loop]
for (var i9 = 0; (() => {
    var n10 = 7;
    var b11 = i9 < n10;
    return b11;
})(); (() => {
    const n13 = i9++;
})()) {
    var s18 = "a";
    for (let i19 = 0; i19 < 1; i19++) {
        s18 += 1.5;
    }
    s18 + 1;
}
__probe("step", o7, f6, big5, s4, b3, v2);
// [function_call]
const v24 = f1(s4, n0, s4);
__probe("step", v24, o7, f6, big5, s4, b3);
// [number_computation]
var o25 = Math;
var n27 = ~10;
var n28 = n27 << n27;
let n29 = +n28;
var b30 = !10;
const n31 = o25.sqrt(n28);
__probe("step", n31, b30, n29, n28, n27, o25);
// [promise_settled]
const o34 = Promise.reject(b30);
// [promise_then]
var f35 = function (p36) {
    __probe("step", p36, f35, o34, n31, b30, n29);
    var o38 = Promise.resolve(p36);
    return o38;
};
var f39 = function (p40) {
    __probe("step", p40, f39, f35, o34, n31, b30);
    return n28;
};
const o41 = o34.then(f35, f39);
var o42 = o41;
__probe("step", o42, o41, f39, f35, o34, n31);
