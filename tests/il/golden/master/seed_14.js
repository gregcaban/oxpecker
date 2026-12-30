// [builtin_object_instance]
var f0 = Date;
const o1 = new f0();
// [string]
const s2 = "Ë·";
// [boolean]
var b4 = true;
// [integer]
const n5 = 0b1000110011000001;
// [property_assignment]
o1.then = parseFloat;
__probe("step", n5, b4, s2, o1, f0);
// [length_change]
o1.length = 0;
__probe("step", n5, b4, s2, o1, f0);
// [builtin_object_instance]
let o8 = new Map();
__probe("step", o8, n5, b4, s2, o1, f0);
// [object_literal]
var o22 = {
    f: o8,
    g() {
        this?.[o1];
        var n12 = 4294967294;
        let n14 = 5e-324;
        var n15 = s2 * n12;
        var n16 = +Math;
        var n17 = n12 >>> 3;
        3 + n17;
        let n19 = Math.max(n16, s2);
        const n20 = Math.imul(s2, n19);
        Math.sqrt(Math);
        return n20;
    },
};
__probe("step", o22, o8, n5, b4, s2, o1);
// [activation_pair]
var f23 = function (p24, p25) {
    let n27 = 2147483647;
    let n28 = 1000;
    let n29 = n28;
    var n30 = 0;
    n29 = p25 >>> n30;
    const n33 = n27 < n27 ? n27 : n27;
    n29 = n33;
    const n34 = n27 * n27;
    n29 = n34;
    const b35 = n27 < p25;
    n29 = b35 ? n27 : p25;
    let n37 = ~n27;
    n29 = n37;
    var n38 = n27 + n29;
    return n38;
};
var f39 = function (p40, p41) {
    let o42 = arguments;
    const v44 = o42[0];
    let n45 = 2147483647;
    let n46 = n45;
    let n47 = 1000;
    let n48 = n47;
    var n50 = p41 >>> 0;
    n48 = n50;
    n48 = n46 < n46 ? n46 : n46;
    n48 = n46 * n46;
    n48 = n46 < p41 ? n46 : p41;
    n48 = ~n46;
    let n57 = n46 + n48;
    return n57;
};
let n58 = 1000;
var n59 = f23(n58, s2);
var n60 = f39(n58, s2);
var arr61 = [n59, n60];
const arr62 = arr61;
__probe("step", arr62, arr61, n60, n59, n58, f39);
// [update]
f23 &= f39;
__probe("step", arr62, arr61, n60, n59, n58, f39);
// [number_computation]
var n66 = 4503599627370496.0 << Map;
var n67 = Math.trunc(n66);
let b68 = !n66;
var n69 = Map - n67;
Math.max(n67, f39);
__probe("step", n69, b68, n67, n66, arr62, arr61);
n59 << n69;
function f72(p73, p74 = s2, p75, p76) {
    let n77 = p76.length;
    return n69;
}
for (let i78 = 0; i78 < 100; i78++) {
    let n80 = f72(n60, s2, s2, arr61);
}
__probe("warm", f72, n69, b68, n67, n66, arr62);
// [proxy]
new Proxy(Math, { deleteProperty: f72 });
__probe("step", f72, n69, b68, n67, n66, arr62);
// [reflect_call]
let s85 = "a";
const v87 = Reflect.apply(parseFloat, arr62, []);
var v88 = v87;
__probe("step", v88, v87, s85, f72, n69, b68);
// [bigint]
var big90 = 9465n;
__probe("step", big90, v88, v87, s85, f72, n69);
var n91 = f72(n60, s2, s2, arr62);
__probe("changed", n91, big90, v88, v87, s85, f72);
