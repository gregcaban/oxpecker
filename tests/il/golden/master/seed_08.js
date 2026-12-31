// [builtin_object_instance]
let f2 = Array;
const arr3 = new f2(16);
const f4 = Set;
const o5 = new f4();
// [string]
let s7 = "򄵵ÅMþ";
// [do_while_loop]
let n9 = 0;
do {
    var f11 = function (p12, p13) {
        const s15 = p12 + "";
        return s15;
    };
    let arr16 = [];
    var v17 = arr16;
    for (let i18 = 0; i18 < 4; i18++) {
        v17.push(f11("-0", i18));
    }
    var n22 = 3;
    v17.push(f11("-0", n22));
    v17.push(f11("-0", "-0"));
    v17 = f11;
    var n27 = n9++;
} while ((() => {
    const b29 = n9 < 10;
    return b29;
})());
__probe("step", n9, s7, o5, f4, arr3, f2);
// [data_view]
var f30 = ArrayBuffer;
const n31 = 16;
var o32 = new f30(n31);
var o33 = o32;
const f34 = DataView;
var o35 = new f34(o33);
var o36 = o35;
let n37 = 15;
try {
    var n39 = o36.getInt32(n37);
} catch (e40) {
    __probe("catch", e40, n37, o36, o35, f34, o33);
}
__probe("step", n37, o36, o35, f34, o33, o32);
// [regexp_tree]
var o41 = /(?:$)+(c|(?=\b\p{Ll}\P{White_Space}\.)(?=(?:\1)|\(A)(?<=[^\W\u017F]x\/)[\D0-9a-z\-]{2,3}?)/gu;
// [regexp_exec]
var s42 = "0zcc0ca-ac0-99aax";
let v43 = o41.exec(s42);
var v44 = v43;
var v45 = v44?.index;
var v46 = v45;
var v48 = v44?.input;
let v50 = v44?.groups?.g2;
var v51 = v50;
__probe("step", v51, v50, v48, v46, v45, v44);
// [binary]
const v52 = o35 - v43;
__probe("step", v52, v51, v50, v48, v46, v45);
// [super_property_update]
var o54 = {
    __proto__: o5,
    m() {
        super.c ??= v45;
    },
};
var v56 = o54["m"]();
__probe("step", v56, o54, v52, v51, v50, v48);
// [element_retrieval]
let v58 = o41[-1];
__probe("step", v58, v56, o54, v52, v51, v50);
// [promise_combinator]
const f59 = Promise;
const arr60 = [];
var o61 = f59.all(arr60);
var f62 = function (p63) {
    __probe("step", p63, f62, o61, arr60, f59, v58);
    let o65 = Promise.reject(p63);
    return o65;
};
var f66 = function (p67) {
    __probe("step", p67, f66, f62, o61, arr60, f59);
    return p67;
};
let o68 = o61.then(f62, f66);
var o69 = o68;
__probe("step", o69, o68, f66, f62, o61, arr60);
function f70(p71, p72) {
    let arr73 = [-1, 9007199254740992, 5, 4];
    const v74 = s7 && v56;
    return v45;
}
function f75(p76, p77, {a: {set: p78 = o32, __proto__: {foo: p79, [f30]: p80} = o33, ...p81} = o35} = o41, p82) {
    o33.toString = Promise;
    if (arguments == n9) {
        Promise / arr60;
    } else {
    }
    return "m";
}
for (let i91 = 0; i91 < 10; i91++) {
    f70("m", 0);
}
for (let i94 = 0; i94 < 100; i94++) {
    const s96 = f75(16, o69, o35, v56);
}
__probe("warm", f75, f70, o69, o68, f66, f62);
f75(n37, o68, arr60, "m");
f70(v46, 0);
