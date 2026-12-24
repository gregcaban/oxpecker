// [builtin_object_instance]
let o1 = new Date();
// [string]
var s2 = "Ë·";
// [boolean]
var b4 = true;
// [property_assignment]
o1.then = parseFloat;
__probe("step", b4, s2, o1);
// [element_update]
o1[-1] -= 0b1000110011000001;
__probe("step", b4, s2, o1);
// [number_computation]
let o6 = Math;
const n7 = 128;
var n8 = +n7;
var n9 = o6.round(n7);
var n10 = +n7;
let n11 = ~b4;
~n10;
var n13 = b4 * b4;
var n14 = o6.abs(n10);
__probe("step", n13, n11, n10, n9, n8, n7);
// [builtin_object_instance]
const o16 = new WeakSet();
__probe("step", o16, n14, n13, n11, n10, n9);
// [special_number]
const n17 = Infinity;
__probe("step", n17, o16, n14, n13, n11, n10);
// [super_property_update]
var o19 = {
    __proto__: o1,
    m() {
        super.next *= n9;
    },
};
const s20 = "m";
var v21 = o19[s20]();
__probe("step", v21, s20, o19, n17, o16, n14);
// [computed_property_removal]
let b22 = delete o16[v21];
__probe("step", b22, v21, s20, o19, n17, o16);
// [complex_for_loop]
for (let [i25, i26] = (() => {
    var n23 = 0;
    let n24 = 1;
    return [n23, n24];
})(); i25 < i26; (() => {
    let n30 = i25++;
    let n31 = i26--;
})()) {
    var f35 = function (p36) {
        let v38 = __pause(p36);
        return v38;
    };
    var arr39 = [1, 2];
    var arr41 = arr39.map(f35);
}
__probe("step", b22, v21, s20, o19, n17, o16);
function f42(p43 = n7, {prototype: p44 = n14} = o6, p45) {
    var o48 = new WeakSet(n13);
    var o50 = {
        __proto__: o48,
        m() {
            super.e <<= n17;
        },
    };
    o50["m"]();
    let o54 = new Object();
    function f55({[Date]: p56, m: p57 = Date, ...p58} = o54, p59) {
        let v60 = s20 << p57;
        return v21;
    }
    f55(o54, Object);
    var o65 = {
        __proto__: o6,
        m() {
            super.valueOf **= p43;
        },
    };
    o65["m"]();
    return o6;
}
for (let i68 = 0; i68 < 100; i68++) {
    f42(n8, o16, n10);
}
__probe("warm", f42, b22, v21, s20, o19, n17);
// [proxy]
new Proxy(o19, { deleteProperty: f42 });
__probe("step", f42, b22, v21, s20, o19, n17);
// [promise_settled]
var f74 = Promise;
let o75 = f74.resolve(n10);
var o76 = o75;
// [promise_then]
var f77 = function (p78) {
    __probe("step", p78, f77, o76, o75, f74, f42);
    throw o76;
};
const o80 = o76.catch(f77);
__probe("step", o80, f77, o76, o75, f74, f42);
// [proxy_operations]
let o81 = Reflect;
var o82 = {};
let f83 = Proxy;
var o84 = new f83(o75, o82);
let o85 = o84;
try {
    o85[n10] = o1;
} catch (e86) {
    __probe("catch", e86, o85, o84, f83, o82, o81);
}
__probe("step", o85, o84, f83, o82, o81, o80);
// [update]
f42 &&= f42;
__probe("step", o85, o84, f83, o82, o81, o80);
f42(n10, o84, n10);
