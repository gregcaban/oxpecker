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
// [method_call]
let s33 = arr14.toString();
__probe("step", s33, v32, v31, arr30, arr29, n28);
// [try_catch_finally]
try {
} catch (e35) {
    var arr36 = [65535];
    var o38 = {
        __proto__: arr15,
        m() {
            super.constructor ??= n24;
        },
    };
    const s39 = "m";
    let v40 = o38[s39]();
} finally {
    var o42 = {
        __proto__: arr30,
        m() {
            super[n5] = v23;
        },
    };
    var s43 = "m";
    o42[s43]();
    o42.d = v31;
}
__probe("step", s33, v32, v31, arr30, arr29, n28);
// [json_text]
var v46 = null;
var v48 = JSON.stringify(arr15, v46);
__probe("step", v48, v46, s33, v32, v31, arr30);
// [regexp_tree]
const o49 = /a/;
__probe("step", o49, v48, v46, s33, v32, v31);
