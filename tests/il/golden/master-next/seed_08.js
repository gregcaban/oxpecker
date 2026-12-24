// [undefined]
const v0 = undefined;
// [builtin_object_instance]
var n1 = 16;
new Array(n1);
var o5 = new Set();
// [complex_for_loop]
for (var [i10, i11] = (() => {
    let n8 = 0;
    var n9 = 6;
    return [n8, n9];
})(); i10 < i11; i10++, i11--) {
}
__probe("step", o5, n1, v0);
// [activation_pair]
var f20 = function (p21, p22) {
    var n24 = 10;
    let n26 = 10;
    n24 += n26;
    n26 = ~p22;
    n26 = p21 % n26;
    const n29 = ~n26;
    n26 = n29;
    n24 = ~n26;
    return n24 + n26;
};
var f32 = function (p33, p34) {
    var f35 = () => {
    };
    var n37 = 10;
    let n39 = 10;
    n37 += n39;
    n39 = ~p34;
    var n41 = p33 % n39;
    n39 = n41;
    n39 = ~n39;
    n37 = ~n39;
    const n44 = n37 + n39;
    return n44;
};
let n46 = f20(7, "-0");
const n47 = f32(7, "-0");
var arr48 = [n46, n47];
var arr49 = arr48;
__probe("step", arr49, arr48, n47, n46, f32, f20);
// [super_property_update]
var o51 = {
    __proto__: arr49,
    m() {
        super.e **= n46;
    },
};
let s52 = "m";
const v53 = o51[s52]();
__probe("step", v53, s52, o51, arr49, arr48, n47);
// [property_increment]
o51[o5];
-0o4;
let v57 = arr48[4]++;
__probe("step", v57, v53, s52, o51, arr49, arr48);
// [direct_call_number_parameter]
function f58(p59, p60) {
    var n62 = p59 % p60;
    const n63 = 2;
    if (p59 == n63) {
        n62 = p60;
    }
    const n66 = --p60;
    n62 = n66;
    const n67 = 256;
    var b68 = p60 != n67;
    if (b68) {
        n62 = p59;
    }
    return [p59, p60, n62];
}
const arr72 = [];
function f73(p74) {
    let arr76 = f58(p74, 3);
    return arr76;
}
var n78 = 1e-15;
try {
    const n80 = arr72.push(f73(1));
} catch (e81) {
    arr72.push(e81.name);
}
try {
    const arr84 = f73(n78);
    arr72.push(arr84);
} catch (e86) {
    let v87 = e86.name;
    arr72.push(v87);
}
try {
    var n90 = arr72.push(f73(v0));
} catch (e91) {
    arr72.push(e91.name);
}
var n94 = 2147483647;
try {
    let n96 = arr72.push(f58(n94));
} catch (e97) {
    arr72.push(e97.name);
}
__probe("step", n94, n78, f73, arr72, f58, v57);
function f100(p101 = 7, p102 = n47, ...p103) {
    let n104 = --p102;
    0o4 <= p102;
    return f20;
}
function f106(p107, p108) {
    var f109 = function () {
        return 0o4;
    };
    return o51;
}
for (let i110 = 0; i110 < 100; i110++) {
    f100();
}
for (let i113 = 0; i113 < 100; i113++) {
    f106(7, v53);
}
__probe("warm", f106, f100, n94, n78, f73, arr72);
f106(n94, arr48);
f100(7, n1, 1);
