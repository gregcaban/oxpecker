// [null]
var v0 = null;
// [string]
const s1 = "\ud800";
// [bigint]
var big2 = 8500n;
// [string]
var s3 = "";
// [pause_in_try_finally]
var arr4 = [];
let arr5 = arr4;
try {
    var n7 = arr5.push("try");
    var n11 = arr5.push(__pause("in-try"));
} catch (e12) {
    var s13 = "catch:";
    arr5.push(s13 + e12);
} finally {
    let s16 = "finally";
    const n17 = arr5.push(s16);
}
__probe("step", arr5, arr4, s3, big2, s1, v0);
// [array_from]
const f18 = Array;
const arr19 = f18.from(s1);
const arr20 = arr19;
__probe("step", arr20, arr19, f18, arr5, arr4, s3);
// [constructor_call]
const arr21 = new f18();
__probe("step", arr21, arr20, arr19, f18, arr5, arr4);
// [compare]
var b22 = arr20 > arr19;
__probe("step", b22, arr21, arr20, arr19, f18, arr5);
v0 < arr4;
