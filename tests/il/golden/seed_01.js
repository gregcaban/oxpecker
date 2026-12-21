// [symbol]
var s1 = "length";
// [array]
Symbol(s1);
var arr3 = [];
// [integer]
var n4 = 9007199254740991;
// [builtin_object_instance]
let o6 = new Date();
__probe("step", o6, n4, arr3, s1);
// [unary]
let n8 = 934;
n8--;
__probe("step", n8, o6, n4, arr3, s1);
// [special_number]
var n10 = Infinity;
__probe("step", n10, n8, o6, n4, arr3, s1);
// [regexp_tree]
let o11 = /(?<=\S|(?!\u0130\s.(?!\wb)|\S|\S+\S(?!(?:)|\w(?:).\$)1))|a{2,}[^\u0000-\u007F\-[\d]\u2028[\s$\D\S]|[\uD800-\uDFFF\-K\D]/gi;
// [regexp_exec]
const v13 = o11.exec("\nK0K ");
var v14 = v13;
let v15 = v14?.length;
var v16 = v15;
let v17 = v14?.index;
var v18 = v17;
var v20 = v14?.groups?.g1;
var v21 = v20;
__probe("step", v21, v20, v18, v17, v16, v15);
function f22(p23 = s1, p24, {message: p25 = n8, f: {foo: {__proto__: p26 = arr3, b: p27, then: p28} = o6, then: p29, value: p30} = o6} = o11, p31) {
    arr3.valueOf;
    const o33 = /(?=a)/;
    return v20;
}
for (let i34 = 0; i34 < 100; i34++) {
    f22("\nK0K ", "\nK0K ", v17, f22);
}
__probe("warm", f22, v21, v20, v18, v17, v16);
// [element_assignment]
o11[9] = Symbol;
__probe("step", f22, v21, v20, v18, v17, v16);
// [typed_array]
const f37 = BigUint64Array;
var o39 = new f37(35);
__probe("step", o39, f37, f22, v21, v20, v18);
// [binary]
const v40 = v18 ?? f37;
__probe("step", v40, o39, f37, f22, v21, v20);
// [regexp_properties]
let v41 = o11.dotAll;
var v42 = v41;
__probe("step", v42, v41, v40, o39, f37, f22);
const v43 = f22("\nK0K ", "\nK0K ", o39, Symbol);
__probe("changed", v43, v42, v41, v40, o39, f37);
