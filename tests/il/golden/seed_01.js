// [symbol]
let f0 = Symbol;
let s1 = "length";
// [array]
f0(s1);
const arr3 = [];
// [integer]
var n4 = 9007199254740991;
// [builtin_object_instance]
var o6 = new Date();
// [integer]
const n7 = 934;
__probe("step", n7, o6, n4, arr3, s1, f0);
// [unary]
let n8 = n7;
n8--;
__probe("step", n8, n7, o6, n4, arr3, s1);
// [regexp_tree]
let o11 = /(?<=\S|(?!\u0130\s.(?!\wb)|\S|\S+\S(?!(?:)|\w(?:).\$)1))|a{2,}[^\u0000-\u007F\-[\d]\u2028[\s$\D\S]|[\uD800-\uDFFF\-K\D]/gi;
// [regexp_exec]
var s12 = "\nK0K ";
const v13 = o11.exec(s12);
var v14 = v13;
var v16 = v14?.length;
var v17 = v14?.index;
var v18 = v17;
var v19 = v14?.groups;
var v21 = v19?.g1;
__probe("step", v21, v19, v18, v17, v16, v14);
function f22(p23 = s1, p24, {message: p25 = n8, f: {foo: {__proto__: p26 = arr3, b: p27, then: p28} = o6, then: p29, value: p30} = o6} = o11, p31) {
    var o33 = new Object();
    var o34 = arguments;
    o34[0] = p31;
    var v36 = o34[0];
    return p23;
}
for (let i37 = 0; i37 < 100; i37++) {
    const s39 = f22(s12, s12, v17, f22);
}
__probe("warm", f22, v21, v19, v18, v17, v16);
// [element_kind_change]
arr3[9] = f0;
__probe("step", f22, v21, v19, v18, v17, v16);
// [typed_array]
var f40 = BigUint64Array;
const o42 = new f40(35);
__probe("step", o42, f40, f22, v21, v19, v18);
// [string_match]
v18 ?? f40;
const o45 = /a/gu;
let o46 = ("x-xaaa~\u2028 aa~\u2028\t\n").matchAll(o45);
const arr48 = Array.from(o46);
var arr49 = arr48;
__probe("step", arr49, arr48, o46, o45, o42, f40);
// [compare]
const b50 = v16 != o45;
__probe("step", b50, arr49, arr48, o46, o45, o42);
// [proxy]
var o51 = {};
const f52 = Proxy;
new f52(arr3, o51);
__probe("step", f52, o51, b50, arr49, arr48, o46);
let s54 = f22(s1, arr49, o45, Date);
__probe("changed", s54, f52, o51, b50, arr49, arr48);
