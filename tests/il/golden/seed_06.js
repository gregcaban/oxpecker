// [symbol]
var f0 = Symbol;
var v2 = f0("");
// [builtin_object_instance]
const o4 = new WeakSet();
// [null]
const v5 = null;
// [computed_property_assignment]
o4[""] = "";
__probe("step", v5, o4, v2, f0);
// [builtin]
var f6 = encodeURIComponent;
__probe("step", f6, v5, o4, v2, f0);
// [trivial_function]
var f7 = function () {
    return o4;
};
__probe("step", f7, f6, v5, o4, v2, f0);
