// [null]
var v0 = null;
// [undefined]
let v1 = undefined;
// [reassignment]
var v2 = v0;
v2 = v0;
__probe("step", v2, v1, v0);
// [integer]
const n3 = 0b10111111111111111111111111111111;
__probe("step", n3, v2, v1, v0);
// [block_statement]
{
}
__probe("step", n3, v2, v1, v0);
// [typed_array]
let f5 = BigInt64Array;
const n6 = 18;
const o7 = new f5(n6);
__probe("step", o7, n6, f5, n3, v2, v1);
