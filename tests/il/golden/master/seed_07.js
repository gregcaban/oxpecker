// [float]
let n0 = 1000000000.0;
// [integer]
var n1 = 256;
// [array]
var arr2 = [n0];
var arr3 = [arr2, arr2];
// [builtin_function]
var f4 = Number;
// [string]
let s5 = "è\\å\u001e򯬟";
__probe("step", s5, f4, arr3, arr2, n1, n0);
// [prototype_overwrite]
!n1;
var f7 = Object;
var o8 = new f7();
let o10 = Object.setPrototypeOf(arr2, o8);
__probe("step", o10, o8, f7, s5, f4, arr3);
// [arrow_function]
var f11 = (p12, p13, p14, ...p15) => {
    function f16(p17, p18) {
        var n19 = 2;
        var v20 = p17 * n19;
        let n21 = 0;
        const v22 = p18 | n21;
        return v20 + v22;
    }
    var arr24 = [];
    var arr25 = arr24;
    var n26 = 3;
    let n27 = 1000;
    function f28() {
        return f16(n26, n27);
    }
    var v30 = f28();
    arr25.push(v30);
    const n32 = 9007199254740992.0;
    let v33 = f16(n32);
    const n34 = arr25.push(v33);
    const v35 = f16(n26, n27, p12);
    arr25.push(v35);
    var v37 = f16();
    const n38 = arr25.push(v37);
    const n39 = 0b1111111111111111;
    return Object;
};
__probe("step", f11, o10, o8, f7, s5, f4);
function f41(p42, p43, p44) {
    [128, 10, 2, 10, 0];
    arr3 > arr2;
    return f11;
}
function f49(p50, p51, p52, ...p53) {
    p53.flatMap(f4, p50);
    return arr3;
}
for (let i55 = 0; i55 < 10; i55++) {
    let f57 = f41(f4, n1, i55);
}
for (let i58 = 0; i58 < 10; i58++) {
    let arr60 = f49(s5, s5, n0, f41, f41, f41);
}
__probe("warm", f49, f41, f11, o10, o8, f7);
const arr61 = f49(f41, "", n0, f4, Object, f49);
f41(f41, n0, n1);
__probe("end", arr61, f49, f41, f11, o10, o8);
