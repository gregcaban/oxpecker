// [string]
const s1 = "\ud800";
var n5 = parseFloat(s1);
__probe("step", s1);
// [direct_call_arity]
function f6(p7, p8) {
    const v9 = undefined;
    var v13 = p7 === v9 ? -1 : p7;
    return v13;
}
const arr14 = [];
var arr15 = arr14;
const n16 = 10;
var n17 = 0;
function f18() {
    var v19 = f6(n16, n17);
    return v19;
}
let v20 = f18();
let n21 = arr15.push(v20);
let n22 = 1e-15;
const v23 = f6(n22);
let n24 = arr15.push(v23);
const v25 = f6(n16, n17, arr14);
var n26 = arr15.push(v25);
var v27 = f6();
var n28 = arr15.push(v27);
__probe("step", n28, v27, n26, v25, n24, v23);
// [array_spread]
let arr29 = [...arr14, n17, n26];
var arr30 = arr29;
__probe("step", arr30, arr29, n28, v27, n26, v25);
// [destruct_array]
let [v31, v32] = arr15;
__probe("step", v32, v31, arr30, arr29, n28, v27);
// [object_reflection]
let f33 = Object;
const o35 = f33.getOwnPropertyDescriptors(arr14);
__probe("step", o35, f33, v32, v31, arr30, arr29);
// [try_catch_finally]
try {
    const n36 = 0b100101101;
} catch (e37) {
    let arr38 = [65535];
    var o40 = {
        __proto__: arr29,
        m() {
            super.constructor ??= n24;
        },
    };
    var s41 = "m";
    o40[s41]();
} finally {
    var o44 = {
        __proto__: o35,
        m() {
            super[n5] = n24;
        },
    };
    var v46 = o44["m"]();
    o35.d = v32;
}
__probe("step", o35, f33, v32, v31, arr30, arr29);
// [json_text]
const v49 = JSON.stringify(n16, null);
var v50 = v49;
__probe("step", v50, v49, o35, f33, v32, v31);
/a/;
