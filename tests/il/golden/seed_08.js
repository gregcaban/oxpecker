// [builtin_object_instance]
var arr3 = new Array(16);
let f4 = Set;
let o5 = new f4();
// [string]
let s6 = "-0";
// [do_while_loop]
let n9 = 0;
do {
    var f11 = function (p12, p13) {
        const s14 = "";
        const s15 = p12 + s14;
        return s15;
    };
    const arr16 = [];
    var v17 = arr16;
    for (let i18 = 0; i18 < 4; i18++) {
        let v20 = f11(s6, i18);
        v17.push(v20);
    }
    const n22 = 3;
    const n24 = v17.push(f11(s6, n22));
    let v25 = f11(s6, s6);
    var n26 = v17.push(v25);
    v17 = f11;
    n9++;
} while ((() => {
    var b29 = n9 < 10;
    return b29;
})());
__probe("step", n9, s6, o5, f4, arr3);
// [data_view]
var o32 = new ArrayBuffer(16);
var o33 = o32;
var f34 = DataView;
var o35 = new f34(o33);
var o36 = o35;
var n37 = 15;
try {
    const n38 = o36.getInt8(n37);
    var n39 = n38;
} catch (e40) {
    __probe("catch", e40, n37, o36, o35, f34, o33);
}
__probe("step", n37, o36, o35, f34, o33, o32);
// [regexp_tree]
let o41 = /(?:$)+(c|(?=\b\p{Ll}\P{White_Space}\.)(?=(?:\1)|\(A)(?<=[^\W\u017F]x\/)[\D0-9a-z\-]{2,3}?)/gu;
// [regexp_exec]
const s42 = "0zcc0ca-ac0-99aax";
var v43 = o41.exec(s42);
var v44 = v43;
let v45 = v44?.index;
var v46 = v45;
var v48 = v44?.input;
var v49 = v44?.groups;
let v50 = v49?.g2;
var v51 = v50;
__probe("step", v51, v50, v49, v48, v46, v45);
// [super_property_update]
o35 - v43;
var o54 = {
    __proto__: o5,
    m() {
        super.c ??= v45;
    },
};
var v56 = o54["m"]();
__probe("step", o54, v51, v50, v49, v48, v46);
// [promise_combinator]
o41[-1];
let f59 = Promise;
const arr60 = [];
const o61 = f59.all(arr60);
var f62 = function (p63) {
    __probe("step", p63, f62, o61, arr60, f59, v56);
    return Promise.reject(p63);
};
var f66 = function (p67) {
    __probe("step", p67, f66, f62, o61, arr60, f59);
    return p67;
};
var o68 = o61.then(f62, f66);
var o69 = o68;
__probe("step", o69, o68, f66, f62, o61, arr60);
function f70(p71, p72) {
    const arr73 = [-1, 9007199254740992, 5, 4];
    const v74 = "򄵵ÅMþ" && v56;
    return v45;
}
function f75(p76, p77, {a: p78 = n9} = o36, p79) {
    let n82 = 65536;
    let n83 = 5e-324;
    var n84 = -1000;
    let n85 = Math.sqrt(1000);
    const n86 = Math.max(1000, n82);
    var n87 = +n84;
    -Math.trunc(n83);
    1000 << n87;
    o41[5] = f66;
    var o93 = {
        __proto__: o54,
        m() {
            super[o68];
        },
    };
    o93["m"]();
    const n96 = o93 / o69;
    return 0;
}
for (let i97 = 0; i97 < 100; i97++) {
    f70("m", 0);
}
for (let i100 = 0; i100 < 100; i100++) {
    f75(i100, o69, o32, o33);
}
__probe("warm", f75, f70, o69, o68, f66, f62);
let n103 = f75(16, o32, arr3, ArrayBuffer);
const v104 = f70("m", v46);
__probe("end", v104, n103, f75, f70, o69, o68);
