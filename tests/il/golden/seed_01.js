// [symbol]
const s1 = "length";
// [array]
Symbol(s1);
let arr3 = [];
// [integer]
var n4 = 9007199254740991;
// [builtin_object_instance]
const f5 = Date;
var o6 = new f5();
__probe("step", o6, f5, n4, arr3, s1);
// [unary]
let n8 = 934;
const n9 = n8--;
__probe("step", n9, n8, o6, f5, n4, arr3);
// [special_number]
var n10 = Infinity;
__probe("step", n10, n9, n8, o6, f5, n4);
// [promise_settled]
const f11 = Promise;
const o12 = f11.resolve(n4);
const o13 = o12;
// [promise_then]
var f14 = function (p15) {
    __probe("step", p15, f14, o13, o12, f11, n10);
    throw p15;
};
var o16 = o13.finally(f14);
const o17 = o16;
__probe("step", o17, o16, f14, o13, o12, f11);
// [update]
/(?<n>a)/y;
s1.big();
n8 /= n4;
__probe("step", o17, o16, f14, o13, o12, f11);
// [reassignment]
n8 = 934;
__probe("step", o17, o16, f14, o13, o12, f11);
function f20(p21, p22, p23, ...p24) {
    p22 ^= o16;
    const n25 = 0b10000000000000000;
    let n26 = 934 >> n25;
    let v27 = p24[4];
    p22 = o16;
    var f28 = function (p29) {
        var v31 = __pause(p29);
        return v31;
    };
    let arr32 = [1, 2];
    var arr33 = arr32.map(f28);
    let arr34 = arr33;
    var o36 = {
        __proto__: arr33,
        m() {
            super.message <<= 934;
        },
    };
    o36["m"]();
    return f14;
}
for (let i40 = 0; i40 < 10; i40++) {
    const f42 = f20(arr3, arr3, n10, f14);
}
__probe("warm", f20, o17, o16, f14, o13, o12);
// [number_to_string]
var n43 = 1;
const s44 = n9.toPrecision(n43);
__probe("step", s44, n43, f20, o17, o16, f14);
// [trivial_function]
arr3[o6];
var f46 = function () {
    return o13;
};
__probe("step", f46, s44, n43, f20, o17, o16);
// [super_property_assignment]
delete o13.toJSON;
var o49 = {
    __proto__: o16,
    m() {
        super.y = n4;
    },
};
let s50 = "m";
let v51 = o49[s50]();
__probe("step", v51, s50, o49, f46, s44, n43);
f20(arr3, o16, n10, o49);
