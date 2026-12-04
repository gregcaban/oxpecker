// [symbol]
let f1 = Symbol;
// [boolean]
f1.toStringTag;
let b3 = true;
// [string]
let s4 = "×Ö¸æQ9";
// [bigint]
var big5 = 65536n;
// [try_finally]
try {
    f1();
    var s7 = s4;
} finally {
}
__probe("step", big5, s4, b3, f1);
// [builtin_object_instance]
const f8 = Date;
var o9 = new f8();
o9.c;
__probe("step", o9, f8, big5, s4, b3, f1);
// [computed_property_retrieval]
const v11 = o9[s4];
__probe("step", v11, o9, f8, big5, s4, b3);
