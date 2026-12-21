// [symbol]
let f0 = Symbol;
// [array]
var v2 = f0("length");
var arr3 = [];
// [integer]
const n4 = 9007199254740991;
// [builtin_object_instance]
const o6 = new Date();
__probe("step", o6, n4, arr3, v2, f0);
// [unary]
let n8 = 934;
n8--;
__probe("step", n8, o6, n4, arr3, v2, f0);
// [regexp_tree]
const o11 = /(?<=\S|(?!\u0130\s.(?!\wb)|\S|\S+\S(?!(?:)|\w(?:).\$)1))|a{2,}[^\u0000-\u007F\-[\d]\u2028[\s$\D\S]|[\uD800-\uDFFF\-K\D]/gi;
// [regexp_exec]
let s12 = "\nK0K ";
const v13 = o11.exec(s12);
var v14 = v13;
let v15 = v14?.length;
var v16 = v15;
var v17 = v14?.index;
var v18 = v17;
let v20 = v14?.groups?.g1;
var v21 = v20;
__probe("step", v21, v20, v18, v17, v16, v15);
function f22(p23 = "length", p24, {message: p25, f: p26} = arr3, p27) {
    var o30 = {
        __proto__: o6,
        m() {
            super.value ||= Infinity;
        },
    };
    const v32 = o30["m"]();
    let s33 = "D×{Þ";
    var v34 = v16 + o11;
    return p24;
}
for (let i35 = 0; i35 < 100; i35++) {
    var v37 = f22(s12, v2, arr3, f0);
}
__probe("warm", f22, v21, v20, v18, v17, v16);
// [computed_property_assignment]
o6[Infinity] = v17;
__probe("step", f22, v21, v20, v18, v17, v16);
// [reassignment]
v16 = v15;
__probe("step", f22, v21, v20, v18, v17, v16);
// [try_catch]
try {
    o11[v17] -= Infinity;
} catch (e38) {
    const s39 = typeof e38;
}
__probe("step", f22, v21, v20, v18, v17, v16);
// [update]
f22 >>= f22;
__probe("step", f22, v21, v20, v18, v17, v16);
