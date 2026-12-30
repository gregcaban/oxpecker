// [symbol]
var f0 = Symbol;
// [array]
f0("length");
var arr3 = [];
// [builtin_object_instance]
const o6 = new Date();
// [integer]
const n7 = 934;
__probe("step", n7, o6, arr3, f0);
// [unary]
let n8 = n7;
var n9 = n8--;
__probe("step", n9, n8, n7, o6, arr3, f0);
// [regexp_exec]
var o11 = /(?<=\S|(?!\u0130\s.(?!\wb)|\S|\S+\S(?!(?:)|\w(?:).\$)1))|a{2,}[^\u0000-\u007F\-[\d]\u2028[\s$\D\S]|[\uD800-\uDFFF\-K\D]/gi;
let s12 = "\nK0K ";
const v13 = o11.exec(s12);
var v14 = v13;
var v15 = v14?.length;
var v16 = v15;
let v17 = v14?.index;
var v18 = v17;
const v19 = v14?.groups;
var v21 = v19?.g1;
__probe("step", v21, v19, v18, v17, v16, v15);
function f22(p23 = "length", p24, {message: p25, f: p26} = arr3, p27) {
    let n28 = 130627.87637289478;
    var o29 = arguments;
    arguments[2] = p27;
    var v31 = arguments[2];
    var v32 = v31;
    var o34 = {
        __proto__: arr3,
        m() {
            super.next ||= v17;
        },
    };
    o34["m"]();
    var n38 = 0x30b;
    n8 & 9007199254740991;
    let o40 = Math;
    o40.floor(1000000000000.0);
    var n44 = 1000000000000.0 + 0o32644;
    var n45 = o40.max(7, n44);
    0o32644 % n44;
    return p23;
}
for (let i47 = 0; i47 < 100; i47++) {
    f22("length", arr3, arr3, Date);
}
__probe("warm", f22, v21, v19, v18, v17, v16);
// [typed_array]
const n51 = 50;
let o52 = new Float32Array(n51);
__probe("step", o52, n51, f22, v21, v19, v18);
// [property_retrieval]
let n53 = arr3.length;
__probe("step", n53, o52, n51, f22, v21, v19);
// [callsite_relink]
var f54 = function (p55, p56) {
    return p55 / p56;
};
var arr58 = [];
var arr59 = arr58;
for (let i60 = 0; i60 < 3; i60++) {
    const n63 = arr59.push(f54(arr58, i60));
}
// [bigint]
var big64 = 1024n;
// [callsite_relink]
const n65 = 256;
var v66 = f54(big64, n65);
arr59.push(v66);
arr59.push(f54(arr58, big64));
__probe("step", v66, n65, big64, arr59, arr58, f54);
let s70 = f22(s12, v15, arr59, Float32Array);
__probe("changed", s70, v66, n65, big64, arr59, arr58);
