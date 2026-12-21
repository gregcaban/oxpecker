// [array]
var arr0 = [];
__probe("step", arr0);
var arr3 = [];
__probe("step", arr3, arr0);
// [typed_array]
var f4 = Int8Array;
var o6 = new f4(32);
__probe("step", o6, f4, arr3, arr0);
function f7(p8, p9, p10 = f4) {
    const o11 = /\n/m;
    const n12 = 64;
    var f13 = function (p14, p15) {
        var n16 = 2147483647;
        let v17 = n16;
        var v19 = 255;
        v19 = v19 | 0;
        v17 += p14;
        let n23 = v17 >>> 0;
        v17 = n23;
        var n24 = 0;
        v19 = v19 | n24;
        v17 += p14;
        v19 = p8;
        let v26 = v19 + v17;
        v17 = v26;
        var arr27 = [v17, v19];
        return arr27;
    };
    var arr28 = [];
    let arr29 = arr28;
    try {
        let arr32 = f13(255, 255);
        arr29.push(arr32);
    } catch (e34) {
        arr29.push(e34.name);
    }
    let n38 = 1000000000000.0;
    try {
        let arr39 = f13(1e+21, n38);
        let n40 = arr29.push(arr39);
    } catch (e41) {
        let n43 = arr29.push(e41.name);
    }
    const n44 = 2147483647;
    try {
        const arr45 = f13(f4, n44);
        let n46 = arr29.push(arr45);
    } catch (e47) {
        const n49 = arr29.push(e47.name);
    }
    const o50 = J;
    try {
        var big52 = o50.takesBigInteger(p8);
    } catch (e53) {
        var v55 = e53.name;
    }
    var n56 = 0;
    var n57 = n56;
    return p8;
}
for (let i58 = 0; i58 < 10; i58++) {
    let b63 = (i58 % 10) == 0;
    if (b63) {
        var f65 = function () {
            return 0;
        };
    }
    const v66 = f7(o6, arr0, f4);
}
__probe("end", f7, o6, f4, arr3, arr0);
