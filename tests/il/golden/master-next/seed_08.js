// [undefined]
let v0 = undefined;
// [builtin_object_instance]
let f2 = Array;
var arr3 = new f2(16);
let f4 = Set;
new f4();
// [string]
let s6 = "-0";
let s7 = "򄵵ÅMþ";
// [do_while_loop]
let n9 = 0;
do {
    let arr11 = [];
    var arr12 = arr11;
    var f13 = function (p14) {
        let n15 = 10.5;
        const n16 = n15;
        var n19 = p14 + 1;
        let v20 = n16++;
        var v21 = v20;
        return n16 + n19;
    };
    var n23 = 1;
    try {
        var v24 = f13(n23);
        let n25 = arr12.push(v24);
    } catch (e26) {
        var v27 = e26.name;
        let n28 = arr12.push(v27);
    }
    var n29 = 1000000000000.0;
    try {
        arr12.push(f13(n29));
    } catch (e32) {
        arr12.push(e32.name);
    }
    arr11[6] >>>= 16;
    n9++;
} while ((() => {
    const b37 = n9 < 5;
    return b37;
})());
__probe("step", n9, s7, s6, f4, arr3, f2);
// [binary]
var n38 = n9 | s7;
__probe("step", n38, n9, s7, s6, f4, arr3);
// [regexp_constructor]
const o42 = RegExp("\\u0130(?:(?<=.\\u00E9[\\w0]\\P{White_Space}|\\..[\\s]\\(|A))", "iu");
let s43 = "İ\nİ";
var v44 = o42.exec(s43);
const v45 = v44;
__probe("step", v45, v44, s43, o42, n38, n9);
// [update]
n9 %= 0o33010;
__probe("step", v45, v44, s43, o42, n38, n9);
// [array]
const arr47 = [16, RegExp];
function f48(p49, p50 = arr47, p51) {
    let v52 = v45[42];
    return v0;
}
function f53(p54, p55, p56, p57) {
    const n58 = --n9;
    var o60 = {
        __proto__: p56,
        m() {
            super.d %= 0;
        },
    };
    var s61 = "m";
    var v62 = o60[s61]();
    const arr63 = [];
    [p56, v62];
    return "\\u0130(?:(?<=.\\u00E9[\\w0]\\P{White_Space}|\\..[\\s]\\(|A))";
}
for (let i65 = 0; i65 < 10; i65++) {
    var v67 = f48(v44, v44, s7);
}
for (let i68 = 0; i68 < 10; i68++) {
    const s70 = f53(s43, 16, arr3, arr47);
}
__probe("warm", f53, f48, arr47, v45, v44, s43);
let s71 = f53(s43, n38, v44, arr47);
f48(arr47, arr47, "\\u0130(?:(?<=.\\u00E9[\\w0]\\P{White_Space}|\\..[\\s]\\(|A))");
__probe("end", s71, f53, f48, arr47, v45, v44);
