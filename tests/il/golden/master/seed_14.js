// [builtin_object_instance]
var f0 = Date;
var o1 = new f0();
// [string]
const s2 = "Ë·";
// [boolean]
var b4 = true;
// [property_assignment]
o1.then = parseFloat;
__probe("step", b4, s2, o1, f0);
// [element_retrieval]
var v6 = o1[-1];
__probe("step", v6, b4, s2, o1, f0);
// [builtin_object_instance]
var f7 = Map;
const o8 = new f7();
__probe("step", o8, f7, v6, b4, s2, o1);
// [object_literal]
var o18 = {
    f: b4,
    b: f7,
    5: f0,
    g() {
        const s10 = typeof 0b1000110011000001;
        var b12 = s10 === "string";
        return f0;
    },
    set a(p14) {
        const f15 = Int16Array;
        new f15(46);
    },
};
__probe("step", o18, o8, f7, v6, b4, s2);
// [unbound_function_call]
let arr19 = [f0];
var v20 = f0.apply(o18, arr19);
__probe("step", v20, arr19, o18, o8, f7, v6);
function f21(p22, {42: p23, toJSON: p24 = o18, d: [{prototype: p25, ...p26} = arr19, {[v20]: p27 = arr19} = arr19, p28, ...p29] = arr19, ...p30} = o8) {
    var v32 = p29();
    return o18 || p25;
}
for (let i34 = 0; i34 < 100; i34++) {
    let v36 = f21(f7);
}
__probe("warm", f21, v20, arr19, o18, o8, f7);
// [plain_function]
function f37(p38, p39, p40, p41) {
    p41 = b4;
    var o42 = Math;
    var n44 = 64;
    var n45 = n44 ** o42;
    let n46 = n45 ** 1000;
    const n47 = n45 / o42;
    var n48 = o42.min(o1, n44);
    o42.imul(v20, n47);
    o42.floor(n48);
    return n45;
}
let n51 = f37(parseFloat, arr19, o8, v6);
__probe("step", n51, f37, f21, v20, arr19, o18);
// [trivial_function]
var f53 = function () {
    return arr19;
};
__probe("step", f53, n51, f37, f21, v20, arr19);
var v54 = f21(f53, o1);
__probe("changed", v54, f53, n51, f37, f21, v20);
