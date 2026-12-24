// [string]
[];
const s1 = "􋉒򹞜µ¹z";
// [integer]
let n2 = 0x6708;
__probe("step", n2, s1);
// [array]
const arr3 = [];
__probe("step", arr3, n2, s1);
// [typed_array]
const f4 = Int8Array;
let o6 = new f4(32);
__probe("step", o6, f4, arr3, n2, s1);
function f7(p8, p9, p10 = f4) {
    /\n/m;
    var n12 = 64;
    function f13(p14, p15) {
        const n16 = p14 - p15;
        var n17 = n16;
        n17 = --p15;
        return [p14, p15, n17];
    }
    let arr21 = [];
    function f22(p23) {
        const arr25 = f13(p23, 255);
        return arr25;
    }
    const n26 = 0;
    let big28 = 1047n;
    try {
        let arr29 = f22(n26);
        var n30 = arr21.push(arr29);
    } catch (e31) {
        var n33 = arr21.push(e31.name);
    }
    try {
        var arr34 = f22(1000000.0);
        arr21.push(arr34);
    } catch (e36) {
        var n38 = arr21.push(e36.name);
    }
    try {
        var arr39 = f22(big28);
        arr21.push(arr39);
    } catch (e41) {
        var v42 = e41.name;
        const n43 = arr21.push(v42);
    }
    const n44 = 0;
    try {
        var arr45 = f13(n44);
        arr21.push(arr45);
    } catch (e47) {
        arr21.push(e47.name);
    }
    var n52 = 0;
    return f13;
}
for (let i53 = 0; i53 < 100; i53++) {
    let n55 = 45;
    var b56 = i53 == n55;
    if (b56) {
        f7(n55, arr3, f4);
    }
    let f59 = f7(n2, arr3, f4);
}
__probe("end", f7, o6, f4, arr3, n2, s1);
