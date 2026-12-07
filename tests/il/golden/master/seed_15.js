// [integer]
var n0 = 4294967294;
// [symbol]
var f1 = Symbol;
const v2 = f1.toStringTag;
// [bigint]
let big5 = 65536n;
// [try_finally]
try {
    [true, f1, "×Ö¸æQ9", true, n0];
} finally {
    let f7 = f1;
    f7 = f1;
    var o9 = {
        m() {
            super["×Ö¸æQ9"] = true;
        },
    };
    const v11 = o9["m"]();
}
__probe("step", big5, v2, f1, n0);
// [builtin_object_instance]
var f12 = Date;
var o13 = new f12();
o13.setFullYear(n0);
__probe("step", o13, f12, big5, v2, f1, n0);
// [array_buffer]
let n16 = 8;
var o17 = new ArrayBuffer(n16);
var o18 = o17;
__probe("step", o18, o17, n16, o13, f12, big5);
// [element_assignment]
o18[0] = f1;
__probe("step", o18, o17, n16, o13, f12, big5);
// [super_property_assignment]
var o20 = {
    __proto__: o17,
    m() {
        super.then = ArrayBuffer;
    },
};
o20["m"]();
__probe("step", o20, o18, o17, n16, o13, f12);
// [element_retrieval]
const v23 = o20[5];
__probe("step", v23, o20, o18, o17, n16, o13);
// [element_update]
o17[8] |= n0;
__probe("step", v23, o20, o18, o17, n16, o13);
