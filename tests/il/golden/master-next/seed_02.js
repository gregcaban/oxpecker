// [integer]
const n1 = 0o5616;
// [float]
const n2 = 4.94065645841246544e-324;
n2 >>> n2;
__probe("step", n2, n1);
// [typed_array]
let f4 = Int16Array;
let n5 = 8;
var o6 = new f4(n5);
__probe("step", o6, n5, f4, n2, n1);
// [property_retrieval]
var v7 = o6.name;
__probe("step", v7, o6, n5, f4, n2, n1);
