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
// [builtin_object_instance]
o1[-1];
let o8 = new Map();
__probe("step", o8, n5, b4, s2, o1, f0);
// [object_literal]
var o18 = {
    f: b4,
    b: Map,
    5: f0,
    g() {
        var b12 = typeof n5 === "string";
        return f0;
    },
    set a(p14) {
        let n16 = 46;
        var o17 = new Int16Array(n16);
    },
};
__probe("step", o18, o8, n5, b4, s2, o1);
// [strict_function]
var f19 = function (p20, p21, p22) {
    "use strict";
    return p22;
};
// [array]
var arr23 = [];
// [strict_function]
var arr24 = f19(o8, s2, arr23);
__probe("step", arr24, arr23, f19, o18, o8, n5);
// [pause_in_try_finally]
var arr25 = [];
var arr26 = arr25;
try {
    const s27 = "try";
    arr26.push(s27);
    let v31 = __pause("in-try");
    arr26.push(v31);
} catch (e33) {
    var s34 = "catch:";
    arr26.push(s34 + e33);
    const s37 = "in-catch";
    const f38 = __pause;
    const v39 = f38(s37);
    arr26.push(v39);
} finally {
    let s41 = "finally";
    var n42 = arr26.push(s41);
}
__probe("step", arr26, arr25, arr24, arr23, f19, o18);
// [builtin]
let f43 = EvalError;
__probe("step", f43, arr26, arr25, arr24, arr23, f19);
// [while_loop]
let n45 = 0;
while ((() => {
    let n46 = 6;
    return n45 < n46;
})()) {
    let n49 = n45++;
}
__probe("step", n45, f43, arr26, arr25, arr24, arr23);
function f50(p51, p52, p53, p54) {
    var arr55 = [Map, Map, s2, arr23];
    var o57 = new f19(arr25, s2, p53);
    f19 = n45;
    n45 = f19;
    for (let i59 of o57) {
        Symbol.for("10");
    }
    var o65 = {
        __proto__: arr23,
        m() {
            super.message -= p52;
        },
    };
    o65["m"]();
    let s68 = f43 ? s2 : "m";
    let s69 = s2 + s68;
    return 0;
}
for (let i70 = 0; i70 < 10; i70++) {
    f50(arr26, n45, arr25, parseFloat);
}
__probe("warm", f50, n45, f43, arr26, arr25, arr24);
// [super_property_update]
var o74 = {
    __proto__: o8,
    m() {
        super.valueOf **= n45;
    },
};
o74["m"]();
__probe("step", o74, f50, n45, f43, arr26, arr25);
// [for_in_loop]
for (let i77 in arr26) {
}
__probe("step", o74, f50, n45, f43, arr26, arr25);
// [proxy]
new Proxy(o74, { deleteProperty: f50 });
__probe("step", o74, f50, n45, f43, arr26, arr25);
f43 ** f0;
var n85 = f50(arr24, n5, arr23, Map);
__probe("changed", n85, o74, f50, n45, f43, arr26);
