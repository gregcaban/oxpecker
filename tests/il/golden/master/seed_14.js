// [builtin_object_instance]
let o1 = new Date();
// [string]
let s2 = "Ë·";
// [boolean]
const b4 = true;
// [property_assignment]
o1.then = parseFloat;
__probe("step", b4, s2, o1);
// [element_retrieval]
let v6 = o1[-1];
__probe("step", v6, b4, s2, o1);
// [builtin_object_instance]
const f7 = Map;
const o8 = new f7();
__probe("step", o8, f7, v6, b4, s2, o1);
// [object_literal]
var o18 = {
    f: b4,
    b: f7,
    5: Date,
    g() {
        var s10 = typeof 0b1000110011000001;
        const s11 = "string";
        const b12 = s10 === s11;
        return Date;
    },
    set a(p14) {
        var f15 = Int16Array;
        let n16 = 46;
        let o17 = new f15(n16);
    },
};
__probe("step", o18, o8, f7, v6, b4, s2);
// [strict_function]
var f19 = function (p20, p21, p22) {
    "use strict";
    return p22;
};
// [array]
var arr23 = [];
f19(o8, s2, arr23);
__probe("step", arr23, f19, o18, o8, f7, v6);
// [pause_in_try_finally]
const arr25 = [];
var arr26 = arr25;
try {
    var n28 = arr26.push("try");
    const s29 = "in-try";
    const n32 = arr26.push(__pause(s29));
} catch (e33) {
    let n36 = arr26.push("catch:" + e33);
    var f38 = __pause;
    let v39 = f38("in-catch");
    const n40 = arr26.push(v39);
} finally {
    arr26.push("finally");
}
__probe("step", arr26, arr25, arr23, f19, o18, o8);
// [while_loop]
let n45 = 0;
while ((() => {
    var n46 = 6;
    let b47 = n45 < n46;
    return b47;
})()) {
    let n49 = n45++;
}
__probe("step", n45, arr26, arr25, arr23, f19, o18);
function f50(p51, p52, p53, p54) {
    var arr55 = [f7, f7, s2, arr23];
    const big56 = 65536n;
    new f19(arr25, s2, p53);
    f19 = n45;
    n45 = f19;
    var v58 = new.target;
    return 0b1000110011000001;
}
for (let i59 = 0; i59 < 10; i59++) {
    var n61 = f50(arr26, 0b1000110011000001, arr23, f19);
}
__probe("warm", f50, n45, arr26, arr25, arr23, f19);
// [unbound_function_call]
const f62 = parseFloat.bind(o1);
__probe("step", f62, f50, n45, arr26, arr25, arr23);
// [super_property_update]
var o64 = {
    __proto__: o8,
    m() {
        super.message -= n45;
    },
};
var s65 = "m";
o64[s65]();
__probe("step", s65, o64, f62, f50, n45, arr26);
f50(arr25, arr23.length, arr26, EvalError);
