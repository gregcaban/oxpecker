# The findings, explained

What oxpecker has found in Rhino `b95f75d` so far, one entry per root cause, with the program
that shows it, what each mode does, which mode is right, and what we know about why. Written
2026-10-27 from `tests/regressions/` (41 reproducers, 7 of them under `master-only/` because they
do not show on the 1.9.2 release the harness runs since 2026-10-28), `tests/seeds/` (2), the unsorted
`tests/findings/` (3 reduced files, 5 hard + 1 soft + 18 java-types records) and the two scratch
checks described in §6. Upstream status (issues, test262 expectations) is in
`docs/upstream-crosscheck.md`; this document does not repeat it beyond a pointer per family.

Every reproducer replays with `oxpecker diff <file>` (add `--language-version 250` where the
file header says so). §1 explains how to read what `diff` prints.

## 1. Reading a finding

A **finding** is a program on which Rhino's two execution modes, the interpreter and the
bytecode compiler, disagree, or on which either mode lets a raw Java exception escape. The
harness runs the same source in both modes in one JVM, records the completion value, every
`__probe(label, ...)` call as a canonical snapshot, the Java class of every number and string
the probes saw, and `compare.py` turns the two records into a **verdict**:

| kind | meaning |
|---|---|
| `hard` | a mode crashed with a Java exception, or status / value / probe snapshot / thrown error differ |
| `soft` | only error messages differ, or one mode timed out |
| `java-types` | JS behaviour is identical; only the Java class of a number or string differs (`Integer` vs `Double`, `ConsString` vs `String`) |
| `skip` | the compiled mode fell back to the interpreter (class-size limit), or both modes report `unsupported` |

`oxpecker diff` prints the verdict and then, for every recorded field that differs, the first
character at which the two modes diverge, with 60 characters of context each side and `▶` at
the divergence. Three things trip people up:

- **`compiledActually: False vs True` is noise.** It records whether the run really compiled.
  It is always `False` for the interpreted run and `True` for the compiled one, so it shows up on
  every finding and carries no information. (Worth skipping in `cmd_diff`.)
- **Probe arguments are numbered with the label as `arg0`.** In
  `__probe("p10", x2, f3, o2, o3, a1, a2, o4, x3)` the verdict's `arg6` is `a2`, the seventh
  value in the call, not the sixth.
- **`traceJavaTypes` repeats the same difference from the Java side.** Each `|` column lists the
  Java classes of the values inside that argument, so an array that gained an element in one
  mode also gains a type in that column. That is a consequence, not a second finding. The
  `java-types` verdict is reserved for runs where the JS values agree.

One classification gotcha: an error-message difference is `soft` when the error escapes as a
throw but `hard` when the program stringifies it (`e.message` into a probe makes it a value
difference). §5.7 has the example.

## 2. The map

Sixty-three entries (61 reproducers, two of them symptoms of one cause, plus the two seeds,
the continuation difference and the soft record), grouped by the part of Rhino that is wrong.
"Right" names the mode that follows the spec; "both wrong" means neither does.

| family | findings | right |
|---|---|---|
| 3. Compiled mode's integer typing | direct recursive call, `++`/`--` int32 wrap, `-0` lost (two forms), BigInt in a number-typed local (two forms), boxed `Double` identity, Java `Integer` vs `Double` | interpreted (Java types: neither, by design) |
| 4. Compiled mode and object shape | Proxy `has` before `get`, arrow `prototype`, generator-method `prototype` | interpreted (generator method: both wrong) |
| 5.1 Interpreter and `super` references | computed `super[k]` update, `super.x++` on a string, `super.p ||=` write-back, `super.p /=` receiver, GetSuperBase ordering (seed) | compiled |
| 5.2 Interpreter frames and argument arrays | `apply` with an array-like into a rest parameter, `apply` with an array from a local into a rest parameter (crash), re-entrant generator `next()`, object-rest from a Proxy with a Symbol key | compiled (object-rest: both wrong) |
| 5.3 Compiled code the JVM rejects | relational argument stack underflow, `z((yield 3))`, `obj[p] &&= v`, `yield` in a default parameter, `yield` from a `catch` inside `for-of`, a number-typed computed key with a rest element in an object pattern (master) | interpreted |
| 5.4 Compiled generators and `finally` | nested `finally`/`throw` escapes the `catch`, abrupt `finally` completion (seed), the block scope lost at a `yield` after a try/catch, a throw after an inner try/catch not caught | interpreted |
| 5.5 Java exceptions escaping both modes | 21 reproducers, from `Array.find()` to `new Int8Array({length: 2**53})`, `new Date(-2**31, -2**31)` and a Java wrapper's `__proto__` | neither |
| 5.6 Expected differences | continuations | by design |
| 5.7 Soft | Symbol comparison message | neither |
| 5.8 Compiled `super` in a block with `let`/`const`, a `with` block, a `for (let ...)` body or a `catch` clause | `ClassCastException` at the super reference (three reproducers) | interpreted |
| 5.9 Compiled `with` over a Java object | `ClassCastException` at the first name read in the block | interpreted |
| 5.10 Compiled rest parameter of a direct-call target | `rest` is the first extra argument, not an array | interpreted |
| 5.11 Labelled `for` with a loop in a function in its head | `continue L`: compiled "unlocated label", interpreted skips the update | both wrong |
| 5.12 Interpreted object spread of a number | `{ ...127 }` has the members of `java.lang.Integer` | compiled |
| 5.13 Interpreted `return()` into a `finally` that yields | `TypeError: Yield from closing generator`; through a `yield*`, an `InternalError` no `catch` sees | compiled |
| 5.15 Numeric keys in object patterns | a fractional or large key is cut to an int; a numeric key is not left out of the rest element (master). No reproducer file: the modes agree | neither |
| 5.16 The second interpreter (`master`) | an integer literal is a `Double` at the Java boundary; the stack-depth limit is not kept | the other two modes (Java types: neither, by 3.6) |
| 5.17 Proxies, every mode | a prototype cycle made through a proxy is not refused and the next lookup hangs; on master a `set` trap that forwards with the receiver recurses until the stack is gone. No reproducer file: the modes agree | neither |
| 5.14 Master only | `this` undefined under `executeScriptWithContinuations`, compiled strictness not restored after a throw, a typed array from the array iterator prototype, the Java map iterator prototype, a Symbol as the computed key of an object pattern with a rest element | compiled; interpreted; neither; neither; compiled |

## 3. Compiled mode's integer typing

Rhino's compiler has an optimizer pass that types function locals and some expressions as
`int` or `double` and emits primitive JVM arithmetic for them, while the interpreter boxes every
number as a `java.lang.Double` and goes through `ScriptRuntime`. Most of the compiled-mode
value bugs are this pass choosing `int` where the spec needs a double, or choosing a number
where the value is not one. The upstream reading (issue #2407, aardvark179's comment) is that
the single-step IR to bytecode design makes this hard to fix piecemeal.

### 3.1 Direct recursive call with `=== 0` returns the wrong value

`tests/regressions/direct-recursive-call-completion.js`

```js
function r(n) { return n === 0 ? 0 : r(n - 1) + 1; }
r(3);               // interpreted 3, compiled 1
```

A top-level function that calls itself directly, with a strict-equality base case, returns as
if the recursion stopped one level in. `n == 0`, `n <= 0` and `n < 1` agree between modes, and
so does any non-direct call (a function expression, or calling through a local alias). The
compiler's "direct call" optimisation passes numeric arguments unboxed to a specialised entry
point, and the `===` on the unboxed value apparently compares against the wrong thing. This is
the one finding already filed upstream (#2407, open since 1.7.7.2).

The fuzz record `tests/findings/hard-4bb37440c8.js` (`f2(12)` is 8192 interpreted, 4
compiled) is this bug, not int32 wrap as `docs/upstream-crosscheck.md` §6.2 guessed: the same
function with `n == 0` instead of `n === 0` gives `EQUAL` (checked 2026-10-27).

### 3.2 `++` and `--` wrap at int32

`tests/regressions/compiled-increment-int32-overflow.js`

```js
var n = 2147483647; n++;     // interpreted 2147483648, compiled -2147483648
var m = -2147483648; m--;    // interpreted -2147483649, compiled 2147483647
var o = {p: 2147483647}; o.p++;   // same wrap on a property
```

Only the update operators, and only where the target is not an optimizer-typed local: top-level
variables, locals of functions that need an activation (`eval`, `arguments`, `with`), object
properties and array elements. `n += 1` and `n = n + 1` are correct, and `n++` inside a plain
function is correct because the optimizer gives it a `double` slot. The generic increment path
in compiled code evidently does its arithmetic on a Java `int` when the boxed value is an
`Integer`, which it is in compiled code (see §3.6) and never in the interpreter. The 2026-10-19
fuzz records `hard-07c088bb4e` and `hard-3bf16ac33e` (`2147549183 vs -2147418113`) were
attributed to this family by signature; they were not kept as files.

### 3.3 Negative zero lost

`tests/regressions/compiled-negative-zero-lost-in-int-arith.js` and
`compiled-top-level-multiply-by-zero-loses-sign.js`

```js
var n = -1; n * 0;           // interpreted -0, compiled 0
var x = -3; var y = x * 0;   // Object.is(y, -0): interpreted true, compiled false
```

Two reductions of one mechanism: a top-level variable holding a small integer is kept as an
`int` by the compiled code, and `int * 0` cannot represent IEEE `-0`. Inside a function both
modes give `-0`; a literal `-3 * 0` is constant-folded to `-0` by both. Hypothesis found the
first form on the first day; the fuzz loop found the second a week later through
`number_computation`, and six more array-shaped signatures (`[-0,-1,-2]` vs `[0,-1,-2]`) are
the same bug escaping the signature suppression. The scalar signatures are in
`tests/known_signatures.txt`.

### 3.4 BigInt in a number-typed local

`tests/regressions/compiled-bigint-in-number-typed-local.js` and
`t262-bigint-to-number-overflow-throws.js`

```js
function f() { var b = -1n; return b; } f();         // interpreted -1n, compiled TypeError
function f(a) { var n = a * a; return n; } f(10n);   // interpreted 100n, compiled TypeError
function f() { var x = 2n ** 1024n; return Number(x); } f();   // interpreted Infinity, compiled TypeError
```

The optimizer treats unary `-`, `~`, `*`, `%`, `**` and `++` as always numeric and gives the local a
`double` slot. When the operand is a BigInt the store into that slot throws
`TypeError: Cannot convert BigInt to a number`. `var b = 1n` (no operator), `return -1n` (no
local), top-level `var b = -1n` (no optimizer) and `n = a + a` (`+` may concatenate, so it is
not assumed numeric) all agree. The test262 `Number(2n ** 1024n)` finding was recorded first and
is a symptom of this one.

**Second form: a relational comparison with a number literal.**
`compiled-bigint-relop-number-literal-local.js` (found by the hour-long campaign of 2026-10-27):

```js
function lt(v) { return v < 5; } lt(1024n);            // interpreted false, compiled TypeError
function local() { var b = 1024n; return b < 5; }      // same
```

No numeric operator touches the variable; comparing a local or parameter with a number literal
(`<`, `<=`, `>`, `>=`, either operand order, `5.5` too) is enough for the same
`Cannot convert BigInt to a number`. The literal's side can also be a local the optimizer
types as a number (`const n = 5; v < n`), and the BigInt side can be a captured top-level
variable (`var top = 1024n; function f() { return top < 5; }`). `==`/`===`, a string literal,
an untyped operand (`v < five` with `five` a parameter), the top level, and a function with a
`try/catch` (which forces an activation frame) all agree.

### 3.5 One boxed `Double` per constant

`tests/regressions/compiled-boxed-number-constant-identity.js`

```js
function f1() { return J.echo(3 + 1e21); }
function f2() { return J.echo(3 + 1e21); }
f1() === f2();      // interpreted false, compiled true
```

Compiled code folds the constant and keeps a single boxed `java.lang.Double` for it in the
class's constant pool, so every evaluation hands Java the same object; the interpreter boxes a
fresh one each time. Pure JS cannot see this. It becomes visible through any host function that
returns its argument unchanged (`J.echo` in the harness, any identity-preserving embedder API),
because `===` on two host-returned wrappers compares Java references. Eight fuzz signatures of
the form `@N[Java java.lang.Double]` were this.

### 3.6 Java sees `Integer` from compiled code and `Double` from the interpreter

`tests/regressions/java-int-literal-double-vs-integer.js` and the 18 records in
`tests/findings/java-types.jsonl`

This is the one family where neither mode is "wrong" by the JS spec, and upstream treats it as
by design (#350, #1202, #1203), but an embedder that casts `(Integer) r` or switches on
`getClass()` sees the split, which is why the harness records it as its own verdict kind.

All 18 fuzz records reduce to the same rule, confirmed with one program on 2026-10-27:

```js
function f1(a0) { var n1 = 1; var n2 = ~n1; n2 += n2; return n1 + n2; }
function f2(a0) { var z = arguments.length; var n1 = 1; var n2 = ~n1; n2 += n2; return n1 + n2; }
var o = {a: 255};
var a = [1, 2];
__probe("p", f1(0), f2(0), o.a, a[0], 1e21 ? 2 : 3);
//  interpreted: Double | Double  | Double  | Integer | Double
//  compiled:    Double | Integer | Integer | Integer | Integer
```

- The interpreter boxes numeric literals as `Double` wherever they appear: top level, object
  literal values, conditional branches, function locals, arguments. Compiled code boxes
  int-valued literals as `Integer`, and `ScriptRuntime`'s generic arithmetic on two `Integer`s
  keeps the result an `Integer`.
- Optimizer-typed function locals come out as `Double` in both modes (`f1` above), because the
  `double` slot is boxed on return. A function that needs an activation (`f2`, through
  `arguments`) takes the generic path and returns `Integer` in compiled mode. So the direction
  is not "compiled is always `Integer`"; it depends on which path the value took.
- Dense array literal elements are `Integer` in both modes (`a[0]` above); the holey literal in
  `java-types[1]` (`[1, "a", {}, , 5]`) gave `Double` interpreted, so sparse storage differs.
- Results of `|`, `<<`, `%`, `-`, `+` and `*` on int-valued operands follow the operand boxing:
  the fuzz records are those operators in `callsite_relink`, `direct_call_arity`,
  `jit1_function` and `numeric_local_type_flip` bodies, plus `rest.length`, `arr.concat([1,2,3])`
  and property values read back from object literals.

The README's "Java types" section lists which embedder-facing APIs hand Java the raw object
(host `Callable`s, the completion value, `ScriptableObject.getProperty`) and which coerce first
(LiveConnect method calls, where every number becomes `Double`).

## 4. Compiled mode and object shape

### 4.1 Proxy `has` trap fires on a property read

`tests/regressions/compiled-proxy-extra-has-trap-on-get.js`

```js
var log = [];
var p = new Proxy({}, {
  get(t, k, r) { log.push("get:" + String(k)); return Reflect.get(t, k, r); },
  has(t, k)    { log.push("has:" + String(k)); return k in t; }
});
var x = p.x;    // interpreted ["get:x"], compiled ["has:x", "get:x"]
```

A named property read is a [[Get]]; a Proxy with no `get` trap forwards to the target and
never consults `has`. Compiled code probes [[HasProperty]] first. Indexed reads (`p[1]`) agree.
Reduced again on 2026-10-27 from `tests/findings/hard-ebd76c3473.js`: `typeof p.a` and bare
`p.a` both log `["a"]` with only a `has` trap installed, so it is the property-get path, not
`typeof`. Nothing upstream mentions it.

### 4.2 Arrow functions get a `prototype`

`tests/regressions/arrow-function-has-prototype-compiled.js`

```js
var f = () => 10;
typeof f.prototype;    // interpreted "undefined", compiled "object"
```

Arrows must not have a `prototype` property. Compiled code presumably creates function objects
through a path that installs one regardless of kind. Upstream fixed the same thing for methods
(PR #2031); arrows were missed. Found by replaying Rhino's own `arrowfn.jstest` corpus.

### 4.3 Generator methods: `prototype` wrong interpreted, absent compiled

`tests/regressions/t262-generator-method-prototype-chain.js`

```js
var method = { *method() {} }.method;
Object.getPrototypeOf(method.prototype) === %GeneratorPrototype%
// interpreted: false (prototype exists, chain is Object.prototype)
// compiled:    TypeError, method.prototype is undefined
```

Both wrong, differently: the spec wants a `prototype` whose [[Prototype]] is
%GeneratorPrototype%. The test262 file is listed as failing in all modes upstream, so the mode
difference is not recorded; #1904 is the same area.

## 5. The rest

### 5.1 Interpreter and `super` references

Four reproducers and one seed, all in the interpreter's handling of `super.p` / `super[k]` as
an assignment target in an object-literal method. The compiled mode is right in every case. The
test262 entry upstream tags as failing in `{interpreted,debugger}` only
(`prop-expr-getsuperbase-before-topropertykey-putvalue-increment.js`, reproduced as
`tests/seeds/test262-super-getsuperbase-before-topropertykey.js`) is the same code.

**Computed update returns the key.** `interpreted-computed-super-update.js`:

```js
var proto = {p: 1};
var o = { __proto__: proto, inc(k) { return ++super[k]; }, dec(k) { return super[k]--; } };
o.inc("p");    // interpreted "p", compiled 2
o.dec("p");    // interpreted leaves an own property "0" with value "p" on o
```

The symptom is consistent with the interpreter's icode for a computed super update swapping
key and value on its stack: the key ends up where the value should be and the old value
becomes the property name. (Mechanism inferred from the outputs, not read from the source.) The
fuzz records
`hard-49b2af89f8` (`"NaN": "p"` vs `"p": NaN`), `hard-c2a25a910c`, `hard-5147da45df` and the
fifth entry of `tests/findings/hard.jsonl` (`"-2": "p"` vs `"p": -2`) are all this: the own
property's name is the stringified old value and its value is the key.

**`super.x++` on a string concatenates.** `interpreted-super-increment-string-concat.js`:
`proto.x = "a"`, `super.x++` leaves `"a1"` interpreted and `NaN` compiled. The update
operator must apply ToNumber; the interpreter routes a super-property update through the
generic `+`.

**Short-circuit assignment writes the read value back.**
`super-logical-assign-proto-writeback-interpreted.js`:

```js
var arr1 = [5];
var o = { __proto__: arr1, m() { super.__proto__ ||= 5; } };
o.m();
Object.getPrototypeOf(o) === Array.prototype   // interpreted true, compiled false
```

`||=` with a truthy left side must not assign. The interpreter performs the PutValue anyway,
and because `__proto__` is an accessor on `Object.prototype`, the write-back of the value read
through `this` (Array.prototype) changes the object's prototype. `+=` assigns in both modes
and agrees, which is why only the short-circuit operators show it.

**Compound assignment reads with the wrong receiver.**
`super-compound-assign-wrong-receiver-interpreted.js`: a getter on the prototype that reports
its `this` sees the prototype under `super.g += ""` interpreted and the instance compiled; with a
typed array as the prototype, `super.length += 1` therefore runs interpreted and throws
`TypeError` compiled. A plain `super.g` read agrees, so the compound path alone passes the home
object instead of `this` to the getter. The form found on master on 2026-10-27, `super.__proto__
/= 10` with a `Date` prototype (interpreted `TypeError` from converting `Date.prototype` to a
number), does not show on 1.9.2; the getter and typed-array forms came from the first 1.9.2
campaign on 2026-10-28. The hour-long 1.9.2 campaign the same day added a form where the wrong
receiver shows as a missing error: with an array prototype whose `toString` is not callable,
`super.__proto__ **= 3` compiled reads the array through the instance and ToPrimitive throws
`TypeError` (correct), while the interpreter reads `Array.prototype` through the prototype and
converts it quietly.

### 5.2 Interpreter frames and argument arrays

**`apply` with an array-like into a rest parameter.** `t262-apply-rest-array-like-wrong.js`:

```js
function f(...args) { return args; }
f.apply(null, { length: 1, 0: 9 });    // interpreted [null], compiled [9]
```

The interpreter's args-array construction for `apply` handles real arrays and `arguments`
objects but hands a rest parameter `null` for the first slot and the array-like itself for
later slots. Upstream fixed three sibling bugs in the same code after the CallFrame refactor
(#2006, #2016, #2035); this instance is new.

**`apply` with an array from a local into a rest parameter.**
`interpreted-apply-local-array-into-rest-parameter-aioobe.js`:

```js
var d = 0;
var f = function (a, b, c, ...r) {
    let arr = [a, r, 1, r];
    if (d++ < 1) f.apply(null, arr);   // interpreted: ArrayIndexOutOfBoundsException
};                                     //   Index 9 out of bounds for length 9
f(1, 2, 3, 4, 5);                      //   at CallFrame.initializeArgs
```

Compiled code makes the inner call. With the literal written in the call
(`f.apply(null, [a, r, 1, r])`) the interpreter is right as well: it is the array read from a
local that goes wrong, in the same args-array code as the case above. On 1.9.2 and on master
`4c3d79b`. Found by the campaign of 2026-12-08 as a runaway recursion that compiled code ended
with a stack overflow; one call is enough.

**Re-entering a running generator.** `t262-generator-resume-from-executing-crash.js`:

```js
var iter;
function* g() { iter.next(); }
iter = g();
try { iter.next(); } catch (e) {}   // TypeError, correct in both
iter.next();                         // interpreted: IllegalStateException: FAILED ASSERTION
```

The first reentrant `next()` throws the right TypeError but leaves the interpreter's saved
frame in a state the next resume cannot clone (`CallFrame.shallowCloneFrozen` asserts).
Compiled mode throws the TypeError both times.

**Object-rest from a Proxy with a Symbol key.** `t262-rest-destructure-proxy-symbol-gopd.js`:
`var { [sym]: _, ...rest } = proxy` where `ownKeys` returns `[sym, "a"]`. The interpreter
throws `TypeError: The object is not a string` trying to coerce the Symbol during the exclusion
check; compiled mode completes but never calls the `getOwnPropertyDescriptor` trap for `"a"`
either. Both wrong.

### 5.3 Compiled code the JVM rejects

Eight reproducers where `Codegen` emits a method the class verifier refuses, or fails while emitting it, so the compiled
mode crashes with a Java error before running a line, while the interpreter runs the same
program normally. These are the easiest to file: the stack trace names the generated method.

| file | program shape | compiled error |
|---|---|---|
| `compiled-relop-arg-stack-underflow.js` | `function a(x) {} function b() { a(1 < 2); }` | `IllegalStateException: Stack underflow: -1` |
| `compiled-yield-call-arg-verifyerror.js` | JS 1.7 generator, `z((yield 3))` | `VerifyError: Bad type on operand stack` |
| `t262-compound-assign-element-verifyerror.js` | `obj[p] &&= 2` inside a function | `VerifyError: Bad type on operand stack` |
| `t262-yield-in-default-param-classfile-crash.js` | `function* g() { (x = yield) => {}; }` | `ClassFileFormatException: out of range variable` |
| `t262-yield-in-forof-catch-verifyerror.js` | `yield` from a `catch` inside `for-of` in a generator | `IllegalStateException: bad local variable type: 0 at index: 10` |
| `compiled-generator-let-in-conditional-block-before-yield.js` | `function* g(c) { if (c) { let x = 1; } yield 1; }` (1.9.2; `const` and `var` compile) | `IllegalStateException: bad local variable type: 0 at index: 7` |
| `master-compiled-object-rest-number-computed-key-verifyerror.js` | `function f(o) { var {[1]: a, ...r} = o; }` (master; 1.9.2 does not parse a computed key in a pattern) | `VerifyError: Bad type on operand stack` |
| `compiled-array-pattern-default-over-number-stack-underflow.js` | `function f() { let [a = 1, b] = 8; }` (1.9.2 and master `a2b607f3c5`) | `IllegalStateException: Stack underflow: -1` |
| `compiled-generator-yield-in-finally-after-object-literal-bad-local.js` | `function* g() { try { var x = {a: 1}; } finally { yield 5; } }` (1.9.2 and master `a2b607f3c5`; with `var x = 1` it compiles) | `IllegalStateException: bad local variable type: 0 at index: 9` |

The last row (census campaign on 1.9.2, 2026-12-29): an array pattern with a default value on
any element, declared in a function, over a source the optimizer types as a number (a literal
or a local holding one). The function need not be called; called, the pattern would throw the
TypeError a number deserves. Without a default, at the top level, or over a parameter, a
string or an array literal it compiles. `var`, `let` and `const` alike. The generators draw
the sources of patterns from values known to be iterable; a mutation put a number there.

Notes per row. The relational-argument case needs the call to be inside another function and
the callee to declare a parameter; `1 < 2` as a direct-call argument is tracked with the wrong
stack depth. Only the parenthesised `(yield 3)` form crashes, since `z(yield 3)` is a
SyntaxError in both modes. The `&&=` / `||=` / `??=` element case affects all three operators
and only the computed-element target; variable, property and super targets are fine. The
default-parameter `yield` should be an early SyntaxError per spec, which neither mode reports;
the interpreter runs it. The for-of case depends on local-slot numbering, so the leading `Err`
declaration in the file is load-bearing, and Rhino's own test262 run expects the two
originating tests to pass, which means its harness preamble probably hides it (unverified).

The computed key with a rest element has a cause read in master's source. The parser keeps a
computed key of a pattern in a temporary `let`, so that it is evaluated once, and gives the
rest operation the keys to leave out, the temporary's name among them, as a property of the
node (`Parser.destructuringObject`, `Node.OBJECT_IDS_PROP`) and not as a child. The optimizer's
pass over the tree that puts a conversion where a number-typed local meets an operand that
must be an object therefore never sees that read, and `BodyCodegen`'s `OBJECT_REST` case
generates it as it is and stores the result with `AASTORE`: a primitive double into an
`Object[]`. So it needs a key the optimizer types as a number (`1`, `1 + 1`, a local that only
holds numbers) and a function around it (a script's top level has no typed locals); a string
key, a call's result, an untyped variable, or the same pattern without the rest element run
the same in both modes. It is the same kind of miss as the `&&=` row: a number-typed local
where the generated code expects an object. A parameter list is where it was found,
`function ({[0o20000000000]: p3, ...p4}) {}`, the day destructured parameters were first
drawn (2026-12-20).

### 5.4 Compiled generators and `finally`

`t262-generator-nested-finally-throw-escapes.js`:

```js
function* f() {
  try { return 42; }
  finally { try { try { return 43; } finally { throw 9; } } catch (e) {} }
}
f().next();    // interpreted {value: 42}, compiled throws 9
```

The `throw 9` must be caught by the enclosing `catch (e) {}`; compiled generator code lets it
escape. A plain (non-generator) function behaves. Rhino's own expectation file tags
`completion-values-fn-finally-abrupt.js` as compiled-only failing (reproduced as
`tests/seeds/test262-completion-values-fn-finally-abrupt.js`), which is the same
`finally`-completion machinery, so these two are worth probing together.

**The block scope lost at a `yield` after a try/catch.**
`compiled-generator-scope-lost-at-yield-after-try-catch.js`, on 1.9.2 and on master 4c3d79b:

```js
function* g(p) {
  {
    let o = 1;
    try { p; } catch (e) { }
    yield 5;
    typeof o;      // compiled, master: "undefined"
  }
  typeof p;        // compiled, master: "undefined"; 1.9.2 crashes on leaving the block
}
```

A compiled generator that yields inside a block scope (a block declaring `let`, a `with`)
after a try/catch statement resumes in the function's own scope, and leaving the block then
drops one scope too many. On 1.9.2 that is `ClassCastException: NativeCall cannot be cast to
NativeWith`, which the script cannot catch. On master, where the chain is not cast, it is
silent: the block's `let` is not defined after the yield, the generator's own parameters and
variables are not defined after the block (a read is a `ReferenceError`, an assignment to the
`let` creates a global), and two blocks deep with two try/catch statements it is a
`NullPointerException` (the scope is null). The interpreter and engine262 keep the scopes.

The cause, read in master's `BodyCodegen` and `IRFactory`: the scope lives in a JVM local
that a generator's prologue sets to the activation on every resumption, and
`generateSaveLocals` saves it across a yield only while the code generator's reference count
for that local is not zero. The count goes up for each scope entered (`ENTER_SCOPE`,
`ENTERWITH`, `CATCH_SCOPE`) and down for each `LEAVE_SCOPE` the code generator visits.
`IRFactory` emits one `CATCH_SCOPE` and two `LEAVE_SCOPE` for a catch clause, one on the way
out of the catch body and one for a catch condition that does not hold; at run time one of
them executes, but the count is kept while generating and takes both. So every try/catch
lowers the count by one for the rest of the function, and one scope deep it reaches zero.
The count predicts every variant tried: two scopes deep with one try/catch agrees and with
two fails; a try/catch at function level before the block is enough, with none in the
block; try/finally without a catch, a `yield` inside the `try`, and a `yield` before the
try/catch all agree, and so does an empty `try` (why was not looked at). On 1.9.2 a block that
declares only `const` agrees, since it makes no scope object there, which is why the
campaign's program (a `const` in the block) differed on master only.

The campaign of 2026-12-08 found it as a 35-line program whose `finally` read the
generator's parameter after an inner generator had been created and run, and the first
write-up called it master-only and tied it to the inner generator. Neither holds: the inner
generator only happened to sit beside the `const` and the try/catch.

**A throw after an inner try/catch is not caught by the outer `catch`.**
`compiled-generator-throw-after-inner-try-catch-not-caught.js`, on 1.9.2 and on master
`a2b607f3c5`:

```js
function* f(p) {
  try {
    try { p; } catch (e) { }
    throw 2;
  } catch (e2) { }      // compiled: not run
}
f(7).next();            // interpreted: done; compiled: throws 2
```

In a compiled generator, once an inner try/catch statement inside a `try` has completed, an
exception thrown in the rest of that `try` passes the outer `catch` and leaves the generator.
By variants on both targets: the inner statement needs a `catch` (with try/finally the outer
catch runs) and need not throw; what is thrown after it may be a `throw`, a call that throws
or a failed lookup, with or without a `yield` in between; an inner try/catch before the outer
`try` and not inside it is fine, and so is a plain function. engine262 agrees with the
interpreters. Rhino's source was not read for this one; whether it is the count above (which
every try/catch lowers) or the exception table is open. Found by the hour on master of
2026-12-31 as an 18-line program after `oxpecker shrink`, whose outer catch printed the
generator's parameter where compiled code printed the error in the caller's catch.

### 5.5 Java exceptions escaping both modes

Twenty-one reproducers where the bug is in a builtin, the parser or the front end shared by both
modes, and a raw Java exception comes out of the engine past any JS `try/catch`. They are not
mode divergences; the harness classes a crash as `hard` so they surface anyway. Grouped by what
should have happened instead.

**Should be a TypeError** (missing argument or receiver check):

| file | call | exception |
|---|---|---|
| `array-find-no-args-aioobe-both-modes.js` | `Array.find()` (Rhino's static generics) | `ArrayIndexOutOfBoundsException` |
| `typed-array-set-no-args-aioobe-both-modes.js` | `new Int16Array(4).set()` | `ArrayIndexOutOfBoundsException` |
| `callsite-tostring-npe-both-modes.js` | `String(new CallSite())` | `NullPointerException` (no stack element) |
| `error-tosource-null-npe-both-modes.js` | `Error.prototype.toSource.call(null)` | `NullPointerException` |
| `t262-string-iterator-prototype-confusion-npe.js` | `iter.next.call(%StringIteratorPrototype%)` | `NullPointerException` (`this.string`) |
| `t262-proxy-gopd-undefined-npe.js` | gOPD trap returns `undefined`, target lacks the key | `NullPointerException` (`targetDesc`) |

The first entry of `tests/findings/hard.jsonl`, `Array.indexOf()` crashing in
`NativeArray.forCtor`, is the `Array.find()` family: the Array generics presumably read
`args[0]` before checking the argument count.

**Should be a RangeError** (size or range check missing):

| file | call | exception |
|---|---|---|
| `t262-typedarray-excessive-length-crash.js` | `new Int8Array({length: 2**53})` | `IllegalArgumentException` |
| `t262-bigint-asintn-large-bits-crash.js` | `BigInt.asIntN(4294967295, 1n)` | `ArithmeticException: BigInteger would overflow` |
| `string-doubling-overflow-negative-array-size.js` | `s += s` until length is exactly 2^31 | `NegativeArraySizeException` |
| `typedarray-from-array-length-2-31-illegalstate-both-modes.js` | `a[2147483647] = 0; new Uint8ClampedArray(a)` | `IllegalStateException: list.length (2147483648) exceeds Integer.MAX_VALUE` |
| `string-padstart-length-2-53-crashes-both-modes.js` | `"m".padStart(2**53)` | `StringIndexOutOfBoundsException: String index out of range: -2` |

The last row is the array form of the first: 1.9.2 throws the RangeError for the array-like
`{length: 2**53}` but not for a real array of length 2^31; master `4c3d79b` runs past the time
limit on it instead. `new Int8Array(2147483646)` is a third shape of the missing size check
(`OutOfMemoryError: Requested array size exceeds VM limit`, after which the harness restarts
its JVM); it has no regression file because the error depends on the JVM's limits. `padStart`
converts its target length to an int that wraps negative (`padStart(3221225471)` fails at index
-1073741826); a small length works. On 1.9.2 and on master `4c3d79b`, found by the first
campaign in which a string was a method's receiver (2026-12-04).

**Should be an Invalid Date** (range check missing):

| file | call | exception |
|---|---|---|
| `date-two-int-min-args-failed-assertion-both-modes.js` | `new Date(-2147483648, -2147483648)` | `IllegalStateException: FAILED ASSERTION` |

Both the year and the month must be -2^31; either one with an ordinary value for the other
gives an Invalid Date in both modes. Master `4c3d79b` crashes the same way.

**Should be a SyntaxError or should compile** (parser or IR bug):

| file | program | exception |
|---|---|---|
| `spread-in-call-crashes-both-modes.js` | `Math.max(...[1, 2])` | `RuntimeException: 190` / `Unexpected node type` |
| `nested-array-comprehension-bad-node-195.js` | JS 1.7 `[[0 for (x in [])] for (y in [])]` | `RuntimeException: 195` (a stray RESETVAR node) |
| `let-genexpr-switch-case-null-tokenstream.js` | JS 1.7 `case (let (a) 0 for (c in 0)):` | `NullPointerException` in the parser |
| `t262-const-nested-array-dstr-npe.js` | `for (const [[x] = [1]] = []; …)` | `NullPointerException` (`VarScope.putConst`) |
| `regexp-lookahead-alternation-unicode-npe-both-modes.js` | a regexp literal: `/(?:)(?:\p{N}\|(?!$.[^\S]\|b.\uD800[^\s\W]\|(?:)\P{Lu}))\uD800$/gu` | `NullPointerException` (`n.kid` is null, in the regexp compiler) |
| `array-literal-holes-and-empty-spreads-aioobe-both-modes.js` | `[, , ..."", ..."", ..."", ...o[0], ,]` (1.9.2) | `ArrayIndexOutOfBoundsException: Index 0 out of bounds for length 0` |

The regexp is as `oxpecker shrink` left it: the shrinker does not work inside a pattern, and
eleven simpler patterns with the same parts compile, so what it needs is not known. It crashes
every mode on 1.9.2 and on master `a2b607f3c5`; engine262 compiles it. The array literal is
1.9.2 only (master throws the TypeError the spread of `undefined` deserves): empty slots
beside several spreads that add nothing crash with or without that last spread, one empty
slot before one empty spread does not. Both from the census campaign on 1.9.2 (2026-12-29).

Spread in call position is the one most likely to bite real code: array spread works, call
spread parses and then neither code generator knows the node. The two JS 1.7 forms are
non-Ecma syntax upstream has discussed removing (#1056).

**Should work or throw a catchable error** (LiveConnect wrapper cast):

| file | program | exception |
|---|---|---|
| `java-array-set-prototype-classcast.js` | `J.intArray(2).__proto__ = {}` | `ClassCastException: NativeJavaArray cannot be cast to ScriptableObject` (`NativeObject.js_protoSetter`) |
| `java-string-wrapper-proto-getter-classcast.js` | `J.echo("").__proto__` | `ClassCastException: NativeJavaObject cannot be cast to ScriptableObject` |
| `java-list-write-at-int-max-index-crashes-both-modes.js` | `J.list()[2147483647] = 3` | `IndexOutOfBoundsException: Index 2147483647 out of bounds for length 3` |

The second row needs no write first: reading `__proto__` from the wrapper of a Java string a
Java method returned is enough on 1.9.2 (fixed on master `4c3d79b`).

The third row is not a cast: a write to a `java.util.List` past its end grows the list to the
index (`l[100] = 1` works), which at 2147483647 is the exception above and at 2147483646 an
`OutOfMemoryError`; a read that far out gives `undefined`. On 1.9.2 and on master
`a2b607f3c5`, every mode (census campaign on 1.9.2, 2026-12-29).

`Object.setPrototypeOf(a, {})` on the same array succeeds and the next read of `a.__proto__`
crashes in `js_protoGetter` instead; the wrapper of a plain Java object (`J.__proto__ = {}`)
throws a catchable `InternalError`. The `__proto__` accessor casts its receiver to
`ScriptableObject`, which the Java wrappers are not: the cast family of §5.9.

### 5.6 Expected differences

Continuations (`new Continuation()`, capture and resume) exist only in the interpreter; the
compiled mode reports `unsupported(continuations)` and the harness logs the pair as a known
signature rather than a finding (`tests/known_signatures.txt`, decision in
`project-continuations-in-scope`). The compiled-mode fallback to the interpreter for oversized
classes is `skip`, not a finding.

### 5.7 Soft: the Symbol comparison message

`tests/findings/soft.jsonl` has one record: `n1 < a0` with a Symbol operand throws
`TypeError: The object is not a number` interpreted and `TypeError: Symbol objects may not be
compared` compiled. Same error class, same place, different message, presumably because the interpreter's
generic comparison reaches ToNumber on the Symbol while compiled code checks for Symbols
first. Reduced on 2026-10-27:

```js
try { -1 < Symbol.iterator; } catch (e) { r = e.name + ": " + e.message; }
```

Note that this reduction is a `hard` verdict, not `soft`, because the message was captured into
a string value. A program that reports its own error messages turns every soft message
difference into a hard one; worth remembering when reading a campaign's hard list.

A second one, in every December campaign: `[1].forEach(12)` throws `TypeError: 12.0 is not a
function, it is number.` interpreted and `12 is not a function, it is number.` compiled, on
1.9.2 and on master. The interpreter's literal is a Java `Double` (§3.6) and the message is
built from its Java text. No reproducer file.

### 5.8 Compiled `super` inside a block that declares `let` or `const`

`compiled-super-in-block-with-lexical-declaration-classcast.js`

```js
var w = { m() { { super.a = 1; const n = 0.1; return this.a; } } };
w.m();   // interpreted 1, compiled ClassCastException: LocalScope cannot be cast to NativeCall
```

An object-literal method that refers to `super` (write, read or method call) inside a block
that also declares a `let` or `const` crashes in compiled mode at the super reference, with a
raw Java `ClassCastException` that no JS `catch` sees. The two parts must share the block:
`var` instead of `let`/`const`, the declaration in a sibling block, the super reference outside
the block, and the same body without the block all agree. Class methods agree in both modes.
Strict mode and nesting the method in a function make no difference. The cast names the
mechanism: the compiled super lookup walks to the enclosing activation and expects a
`NativeCall`, but a block with lexical declarations puts a `LocalScope` in front of it. Found
by `oxpecker fuzz` on 2026-10-28; the interpreter is right.

**Second form: a `with` block or a `for (let ...)` body.**
`compiled-super-in-with-or-for-let-classcast.js` (hour-long campaign of 2026-11-17):

```js
var w = { m() { with ({}) { super.x = 1; } return this.x; } };
var l = { m() { for (let i = 0; i < 1; i++) { super.x = 1; } return this.x; } };
w.m(); l.m();   // interpreted 1, compiled ClassCastException: NativeWith cannot be cast to NativeCall
```

No lexical declaration in a block is needed: any construct that puts a scope object in front
of the method's activation does it, and on 1.9.2 a super *write* is enough here, where the
block form needs a read. Master `4c3d79b` crashes the same way (`WithScope cannot be cast to
NativeCall`). The fuzzer's form was `super.get %= n` in a destructuring for-let loop.

**Third form: a `catch` clause.**
`compiled-super-in-catch-clause-classcast.js` (27-minute campaign of 2026-12-04):

```js
var o = { m() { try { throw 1; } catch (e) { return typeof super.toString; } } };
o.m();   // interpreted "function", compiled ClassCastException
```

The catch clause's scope is one more scope object in front of the activation: `NativeWith
cannot be cast to NativeCall` on 1.9.2, `CatchScope cannot be cast to NativeCall` on master
`4c3d79b`. A read is enough. The fuzzer's form was `super[e] = 10n` in the `catch`.

`compiled-super-after-catch-clause-with-let-classcast.js` (hour on 1.9.2 of 2026-12-31; master
`a2b607f3c5` agrees): the same crash with the `super` after the try/catch statement, when the
catch clause declares a `let`:

```js
var o = { m() { try { throw 1; } catch (e) { let x = e; } return typeof super.toString; } };
o.m();   // 1.9.2: interpreted "function", compiled ClassCastException: NativeWith cannot be cast to NativeCall
```

With an empty catch body the modes agree. A scope of the clause is still the innermost one
after the statement; whether that is the miscount of 5.4 was not read in 1.9.2's source.

### 5.9 Compiled `with` over a Java object

`compiled-with-java-object-name-lookup-classcast.js`

```js
with (J) { __probe("step", typeof sum, Math.abs(-1)); }
// interpreted "function" | 1, compiled ClassCastException: NativeJavaObject cannot be cast to ScriptableObject
```

A `with` statement whose object is a LiveConnect wrapper (the harness's `J`, a Java array from
`J.intArray(2)`, a Java string a Java method returned) crashes compiled code at the first
unqualified name read inside the block, whatever the name resolves to: a member of the Java
object, a global, a `const` of the script. The stack names the mechanism: compiled code links
name reads through `ConstAwareLinker`, which looks for a frozen `const` it can fold; given a
`NativeWith` it steps to the with-object and casts it to `ScriptableObject`, which
`NativeJavaObject` and `NativeJavaArray` are not (they implement `Scriptable` directly).
`typeof name`, writes and calls take other paths and agree; an empty block agrees. Found by
`oxpecker fuzz` on 1.9.2 (hour-long campaign, 2026-10-28), shrunk by the loop itself from a
45-line program to `with (J) { v36 in Math; }`; the interpreter is right. Not checked on master
`b95f75d`.

### 5.10 Compiled rest parameter of a direct-call target

`compiled-rest-param-direct-call-target.js`

```js
function f(a, ...rest) { return rest; }
function g() { return f(0, 7); }
f(0, 7);      // interpreted [7], compiled 7
f(0, 7, 8);   // interpreted [7, 8], compiled 7
```

Once a function with a rest parameter is called by name from inside another function, compiled
code binds `rest` to the first extra argument itself instead of an array of all of them, for
every call of the function: top-level calls, `f.call(...)`, calls through an alias or a
property. Extra arguments past the first are lost; an array argument arrives as the caller's
own array, so `rest.length = 0` empties it (the form the fuzzer saw). The same function with no
caller inside a function agrees, which points at the optimizer's direct-call entry point, where
a called-by-name function gets its parameters as JVM arguments and the rest array is
presumably never built. Found by `oxpecker fuzz` on 1.9.2 (three-hour campaign, 2026-10-29) as
a global array emptied after a warm-up loop; reduced by hand, the interpreter is right. Not
checked on master `b95f75d`.

### 5.11 Labelled `for` with a loop in a function in its head

`labelled-for-head-function-loop-continue.js`

```js
L: for (var a = function () { while (false) {} }, i = 0; i < 2; i++) {
    r.push(i);
    continue L;       // interpreted: never reaches i++; compiled: "unlocated label"
}
```

A labelled `for` or `for-in` whose head holds a function containing a loop, with `continue L`
in the body, is wrong in both modes. Compiled code does not compile: Codegen throws "unlocated
label" before a line runs. The interpreter runs, but `continue L` jumps past the update, so the
loop above never ends (`[0,0,0,0,0]` with a guard; the spec gives `[0,1]`). With `for (;;) {
break; }` as the inner loop the interpreter's CodeGenerator fails an assertion instead. The label, `continue L` (`break L` and a bare
`continue` compile), the function in the head and the loop inside it are all needed; the same
function in a `while` condition or in the body compiles. The inner loop apparently takes over
the label's continue target, which the parser assigns to the next loop it finishes after the
label. Found by `oxpecker fuzz` on 1.9.2 (seeded three-hour campaign, 2026-11-01: a
destructuring `for (let [a, b] = (() => { ... for (let i ...) {} })(); ...)` with `continue
L85`); the loop's shrinker left 24 lines, reduced by hand. Not checked on master `b95f75d`.

The census campaigns of 2026-12-29 met it 115 times on upstream `d98cf9da4e` and again on
1.9.2, inside the body of a function built with `Function(text)`, where every mode runs the
interpreter's code generator and crashes: the failed assertion, or `ClassCastException:
NativeCall cannot be cast to NativeWith` when the function in the head holds a `for-in` over a
`try`. The shrinkers do not reach into the text, so the records are 11 to 13 lines around a
long string; taken out of the string the same programs give the failed assertion or the cast
interpreted and "unlocated label" compiled, which is this section and no new cause.

### 5.12 Interpreted object spread of a number

`interpreted-object-spread-of-number-copies-java-members.js`

```js
var o = { ...127 };
Object.keys(o);   // interpreted: ["getClass", "wait", "readResolve", "hashCode", "notifyAll",
                  //               "equals", "toString", "class", "notify"]
                  // compiled:    []
```

In the interpreter a number spread into an object literal reaches the copy as a
`java.lang.Integer` and is wrapped as a Java object, whose members are then copied as own
properties. Compiled code gives an object without properties, which is what the spec gives (a
number has no own enumerable properties) and what engine262 gives. A string spreads correctly
in both modes (`{0: "a", 1: "b"}`), a boolean gives `{}` in both, and `Object.assign({}, 127)`
gives `{}` in both: it is the spread in an interpreted literal alone. On 1.9.2 and on master
`4c3d79b`. Found by `oxpecker fuzz` on master (2026-12-07), the first campaign with a
generator of object literals with a spread; the loop shrank it to `var o6 = { ...2147483646 };`
and a probe.

The array literal has the same fault on 1.9.2 and both modes are wrong there
(`array-literal-spread-of-number-copies-java-members.js`, census campaign of 2026-12-29):
`[...5]` is a TypeError by the spec, nine Java methods in the interpreter and an empty array
in compiled code. Master `a2b607f3c5` throws the TypeError in every mode.

### 5.13 Interpreted `return()` into a `finally` that yields

`interpreted-generator-return-yield-in-finally-throws.js`

```js
function* g(p) {
    try { yield p; } finally { yield p; }
}
var o = g(1);
o.next();
o.return();   // interpreted: TypeError: Yield from closing generator
              // compiled:    { value: 1, done: false }
```

`return()` on a generator suspended inside a `try` runs the `finally`, and a `yield` there
suspends the generator again: the call answers with the yielded value and `done: false`, which
is what compiled code does. The interpreter throws, keeping the rule of the `close()` of
JavaScript 1.7 generators, where a closing generator may not yield. The same happens when a
`catch` yields first and the `finally` after it. On 1.9.2 and on master `4c3d79b`. Found by
`oxpecker fuzz` on master (2026-12-08), `generator_protocol` being the first generator to
drive a generator object with `return` and `throw` by hand; three of the campaign's signatures
were this.

**Second form: suspended in a `yield*`.**
`interpreted-generator-return-in-yield-star-finally-yields-internalerror.js`:

```js
function* g() {
    try { yield* [1, 2]; } finally { yield 3; }
}
var it = g();
it.next();
try { it.return(7); } catch (e) { }
// interpreted: InternalError: Invalid JavaScript value of type org.mozilla.javascript.EcmaError
// compiled:    { value: 3, done: false }
```

With the generator suspended in a `yield*` (over a generator or an array) the same `return()`
does not give a TypeError a script can catch: the Java `EcmaError` is handed on as if it were
a JavaScript value, and the script ends with an `InternalError` that passes the `try`/`catch`
around the call. With a `finally` that does not yield, or without the `try`, the modes agree.
On 1.9.2 and on master `4c3d79b`; engine262 agrees with compiled code. Two signatures of the
27-minute campaigns and one soft signature of the hour-long one were this.

### 5.14 Master only

Five findings of the December campaigns that 1.9.2 does not have (their files carry
`oxpecker-expect[1.9.2]: equal`); a sixth master-only one, a compiled crash, is the last row of §5.3. A third first filed here, a compiled generator whose
`finally` does not find the generator's parameter, is in 1.9.2 as well and is in §5.4.

**Top-level `this` under continuations.**
`master-interpreted-this-undefined-under-continuations.js`: in a script run through
`Context.executeScriptWithContinuations(script, scope)` the top-level `this` is undefined
where `Script.exec` gives the global object (`typeof this` is still `"object"`; `256 / this`
is `Infinity`). The harness takes that entry point for interpreted code whenever the source
names `__pause` or `Continuation`, so a string holding the name is enough; four signatures of
the campaign were this. It is Rhino's behaviour and not the harness's:
`harness-java/tools/ThisUnderContinuations.java` runs one interpreted script on a scope from
`initSafeStandardObjects()` with Rhino's classes alone, and `tests/test_harness.py` runs the
tool on both targets.

| entry point | 1.9.2 | master 4c3d79b |
|---|---|---|
| `Context.evaluateString(scope, ...)` | global object | global object |
| `Script.exec(cx, scope)` (deprecated) | global object | undefined |
| `Context.executeScriptWithContinuations(script, scope)` | global object | undefined |

On master a scope is a `VarScope` and no longer an object, and the global object is held
beside it (`TopLevel.getGlobalThis()`); the entry points that take no `this` no longer have
one to fall back on. The harness's plain path passes the global object to the three-argument
`Script.exec`, which is why compiled code has it; `executeScriptWithContinuations` has no
such parameter, so an embedder cannot give a script run that way its global object.

**A typed array from the array iterator prototype.**
`master-typed-array-from-array-iterator-prototype-npe-both-modes.js`:
`new Int32Array(ArrayIterator)` (Rhino exposes the prototype as a global) is a
`NullPointerException` in `NativeArrayIterator.isDone` in both modes, the prototype being
iterable but an iterator over no array. The same confusion as the string iterator prototype
of §5.5.

**The Java map iterator prototype.**
`master-java-map-iterator-prototype-npe-both-modes.js`: master also has a global
`JavaMapIterator`, and iterating it (`[...JavaMapIterator]`, `new Map(JavaMapIterator)`,
`JavaMapIterator.next()`) is a `NullPointerException` in both modes ("this.iterator" is
null). A third prototype of the same confusion. On 1.9.2 the name is not defined.

**Compiled strictness not restored after a throw.**
`master-compiled-strictness-not-restored-after-throw.js`:

```js
function strictThrows() { "use strict"; throw 1; }
try { strictThrows(); } catch (e) { }
var o = Object.freeze({ a: 1 });
o.a = 2;      // sloppy code: interpreted ignores the write, compiled throws TypeError
```

A compiled function that exits by an exception leaves the context's strictness as its own
for the rest of the top-level call. After a strict function has thrown, sloppy code is strict
wherever Rhino asks the context at run time and not the compiled code: a write to a frozen
object or a read-only property throws, a function created afterwards has no `arity` (which is
how the campaign saw it: 0 against `null` in a probed method). The other way round is the
worse one: after a sloppy function has thrown into a strict caller, a write to a frozen
object in strict code is silently ignored. The interpreter and engine262 give the sloppy
write no error and the strict one a TypeError; on 1.9.2 both modes do.

The cause, read in master's source: `BodyCodegen`'s prologue calls
`ScriptRuntime.enterFunctionStrictness(cx, isStrict)`, which sets `Context.isStrictMode` and
returns the caller's value, and the epilogue calls `exitFunctionStrictness` with it on the
normal return only. The catch-all handler of a function with an activation calls
`exitActivationFunction` and rethrows; a function with its variables in registers has no
handler at all. The interpreter restores it in a `finally` (`InterpreterV2`) and in
`exitFrame`. A strict function that catches its own exception, one that returns, a class
method and a generator agree. One signature of the campaign of 2026-12-07.

**A Symbol as the computed key of an object pattern with a rest element.**
`master-interpreted-object-rest-symbol-computed-key-typeerror.js`: `let {[s]: v, ...o} = src`
with `s` a Symbol throws `TypeError: The object is not a string` in the interpreter and runs
in compiled code, which engine262 agrees with. Without the rest element both modes read the
property. The rest operation is given the keys to leave out; the interpreter's instruction
turns each computed one into a string first (`Interpreter.DoObjectRest` calls
`ScriptRuntime.toString` on it), which a Symbol refuses, while compiled code passes the key as
it is to `ScriptRuntime.doObjectRest`, which has a case for a Symbol. It is the third fault in
the same forty lines of Rhino: the compiled crash on a number-typed key (§5.3) and the numeric
literal key that stays in the rest object (§5.15) are the other two. Found by the 27-minute
campaign of 2026-12-21, the first with computed keys drawn in patterns.

### 5.15 Numeric keys in object patterns (both modes)

Two findings with no file under `tests/regressions/`, because the two modes agree and a
regression there records a difference between them. Both were read off
`Parser.destructuringObject` in master's source while the computed key of §5.3 was being
reduced, then run, and engine262 gives the other answer for each.

| program | Rhino, both modes | engine262 | targets |
|---|---|---|---|
| `var {1.5: a} = {1.5: "right", 1: "wrong"};` | `a` is `"wrong"` | `"right"` | 1.9.2 and master |
| `var {4294967296: a} = {4294967296: "right", 2147483647: "max"};` | `a` is `"max"` | `"right"` | 1.9.2 and master |
| `var {1: a, ...r} = {1: 2, y: 3};` | `r` has the keys `1` and `y` | `y` alone | master (1.9.2 has no rest element in an object pattern) |

The parser turns a numeric literal key of a pattern into an element read with
`createNumber((int) number)`: the Java cast drops the fraction and stops at 2^31 - 1, so the
pattern reads another property than the one it names. The same holds in a parameter list and
in a destructuring assignment; `0x10` and `1e3` are whole and read the right one. And the
numeric key is not added to the keys the rest element leaves out, as a name or a string key
is, so the property that was taken out by name is in the rest object as well.

### 5.16 The second interpreter (target `master`)

Upstream has two interpreters since 2026-12-20. Target `master` (upstream `a2b607f3c5` since
2026-12-29; what follows was measured at `d98cf9da4e`, a target then called `master-next`)
runs every program a third way, in mode `interpreted-v2`, and a finding says which of the
three modes stands alone (`docs/implementation-generation-layer.md`). What the second
interpreter did with the regressions, with 300 generated programs (seeds 1 to 300) and with a
27-minute campaign of 54,135 programs (2026-12-22 and 23):

- **It stands alone on no hard verdict.** Not in the 300 programs, and not in the campaign:
  the two hard signatures of the campaign that name it alone do not show again when the
  program runs in one JVM (the next point).
- **It shares some of the original interpreter's faults and not others.** Of the regressions
  that are still a mode difference on `master-next`, the second interpreter gives compiled
  code's answer on four where the interpreter is wrong (`apply` into a rest parameter, both
  forms of 5.2; object spread of a number, 5.12; `this` under continuations, 5.14), and the
  interpreter's wrong answer on two (`return()` into a `finally` that yields, 5.13; the
  re-entrant generator `next()` of 5.2, the same failed assertion). The `super` family of 5.1
  is equal on master already and says nothing about it. Where both older modes crash in the
  runtime (5.5) it crashes with them.
- **An integer literal reaches Java as a `Double`.** `var n = 1; __probe("p", n)` passes
  `java.lang.Integer` from the original interpreter and from compiled code and
  `java.lang.Double` from the second interpreter
  (`master-next-interpreted-v2-integer-literal-is-a-double.js`, cut from 45 lines to 2 by
  `oxpecker shrink`). A value Rhino computes as an int (`"ab".length`) is an `Integer` in all
  three. JavaScript sees no difference; a Java embedder that casts does. Since nearly every
  generated program hands an integer to a probe, this is most of what the mode differs in: of
  the 300 programs, it stood alone on a Java type in 10 and all three modes differed in Java
  types in 68 (compiled code has its own `Integer` for `Double`, 3.6). The cause is not read.
- **It does not keep to `Context.setMaximumInterpreterStackDepth`.** With the limit at 20,000
  frames the original interpreter throws `Exceeded maximum stack depth` at 20,000 and the
  second interpreter recurses 25,000 deep. `CallFrameV2` has the same check as `CallFrame`; why
  it does not fire is not read. In the harness an unbounded recursion ends at the instruction
  limit there, a timeout where the other two modes report the stack, and the verdict is
  discarded as before.
- **It has no continuations.** `Context.executeScriptWithContinuations` takes the original
  interpreter's scripts only (it checks for an `InterpreterData`), so a pause is
  `unsupported(continuations)` in the second interpreter as in compiled code: the expected
  difference of 5.6, with the same signatures.

Not Rhino faults, met on the way: a thrown error's message that prints an object by its Java
identity made any two modes differ softly (the comparison canonicalises messages now); and
with a JVM per mode, a program that prints the members of a Java object in Rhino's order can
differ between the JVMs and not between the modes (two hard signatures and a soft one in the
campaign: `nan` before `stringArray` in one process, after it in another, and the candidates
of an ambiguous overload). Such a record is equal when re-run in one JVM, which is what
`oxpecker shrink` does first.

What moving from `master` to `master-next` changed for the two older modes: of the 61
regressions, 4 are fixed upstream (the `Date` assertion and the Proxy descriptor
`NullPointerException` of 5.5, the direct recursive call of 3.1, the object rest over a Proxy
with a Symbol key of 5.2), 2 went from a crash or a throw to a Java type difference only (the
`VerifyError` on `obj[p] &&= v` of 5.3, the Symbol computed key of 5.14), and a regexp literal
in a class file no longer fails. The other 55 behave as on `master`.

**`master` moved to upstream `a2b607f3c5` on 2026-12-29** and has the three modes; there is no
target `master-next` any more. Wherever this document says "master" with a fault, it is the
commit named there (`b95f75d` or `4c3d79b`), and the regression's header says what the
current pin does. Against `4c3d79b`, of the 62 regressions (`oxpecker xver`, every change
read): the seven above, and seven more since `d98cf9da4e`.

- Fixed, the three modes agree: the extra Proxy `has` trap of 4.1, `super` in a catch clause
  (5.8), `new Int16Array(4).set()` (5.5).
- Fixed, with a difference of Java types left (3.6, or the second interpreter's `Double`):
  the rest parameter of a direct-call target (5.10), `super` in a `with` or a `for (let ...)`
  (5.8), strictness not restored after a throw (5.14).
- Still wrong, another way: `super` in a block that declares `let` or `const` (5.8, the first
  file). Compiled code no longer crashes; the read `super.a` gives `undefined` where both
  interpreters give the prototype's value, and the write and the call agree.

Two crashes both older modes share (spread in a call, a nested array comprehension) are a
crash in the second interpreter as well, and their signature now says all three differ, the
exception's message being each mode's own. The other 45 behave as before. The second
interpreter's `Double` for an integer literal is as it was.

### 5.17 Proxies: a prototype cycle and a `set` trap that never returns (every mode)

Two findings with no file under `tests/regressions/`, because every mode does the same and
engine262 does otherwise. Both were met on 2026-12-30 by the proxy generator alone, the day
its handler first had a `set` trap (it had been written under the key `Set`) and its
operations a `Reflect.setPrototypeOf`; each was then written by hand in the variants below
to see what it needs, and judged.

| program | Rhino, every mode | engine262 | targets |
|---|---|---|---|
| `var t = {}; var p = new Proxy(t, {}); Reflect.setPrototypeOf(p, t); t.x;` | the read never returns (the watchdog ends it) | `false` from `setPrototypeOf`, then `undefined` | 1.9.2 and master |
| the same with `Object.setPrototypeOf(p, t)` | the same | a TypeError | 1.9.2 and master |
| `var p = new Proxy({}, { set: function (a, k, v, r) { return Reflect.set(a, k, v, r); } }); p.x = 1;` | the trap is called again from `Reflect.set` until the stack is gone | the target has `x` | master `a2b607f3c5` (1.9.2 sets `x`) |

Without the proxy the cycle is refused: `Reflect.setPrototypeOf(o, o)` answers `false`,
`Object.setPrototypeOf(o, o)` throws, and so does a cycle of two objects. The check walks the
prototype chain of the object it is given, which is the proxy, and the proxy forwards the
write to its target without one, so the target becomes its own prototype and a lookup of a
name it does not have goes round. The third is new since 1.9.2: `Reflect.set` with the proxy
as receiver writes through the receiver, whose `set` trap is where it came from. The
generator avoids both (a new object or null as the prototype; the receiver left out of the
forwarding call most of the time), because a program that hangs costs the loop three seconds.

## 6. Where the findings came from, and what is left unsorted

| source | findings |
|---|---|
| hand smoke test of the harness | 3.1 |
| Hypothesis property test (`tests/test_differential.py`) | 3.3 first form, 5.1 string concat |
| inspector export of the generators | 3.2, 5.1 computed update |
| template runs (`jit*`, `api_*`) | 4.1, 5.5 `Array.find`, `CallSite` |
| capability probe | 5.5 spread |
| replaying Rhino's own suites (`rhino-jstests`, `rhino-mozilla`) | 4.2, 5.3 first two rows, 5.5 comprehension and string doubling |
| replaying test262 (incl. `staging/`, which Rhino never runs) | 4.3, 5.2, 5.3 last three rows, 5.4, six of 5.5 |
| `oxpecker fuzz`, 2026-10-19 | 3.4, 3.5, 5.5 `toSource` |
| completion-rate test of the generation layer | 5.5 `TypedArray.set` |
| `oxpecker fuzz`, 2026-10-26 and 27 campaigns | 3.3 second form, 3.4 second form, 5.1 write-back and receiver |
| `oxpecker fuzz`, 2026-10-28 campaign | 5.8, the wider triggers of 3.4's second form |
| `oxpecker fuzz` on 1.9.2, 2026-10-28 | 5.3 last row; hour-long campaign: 5.9, the ToPrimitive form of 5.1's receiver bug |
| `oxpecker fuzz` on 1.9.2, three-hour campaign, 2026-10-29 | 5.10, 5.5 Java array `__proto__` |
| `oxpecker fuzz` on 1.9.2, seeded three-hour campaign, 2026-11-01 | 5.11 |
| `oxpecker fuzz` on 1.9.2, hour-long campaign with generator processes, 2026-11-17 | 5.5 `Date`, typed array from a 2^31 array, Java string `__proto__`; 5.8 second form |
| `oxpecker fuzz` on master, 27-minute campaigns with the new generators, 2026-12-04 and 07 | 5.5 `padStart`, 5.12; triaged later: 5.8 third form, 5.13 second form, 5.14 strictness and the Java map iterator prototype |
| `oxpecker fuzz` on master, hour-long campaign with the new generators, 2026-12-08 | 5.2 `apply` with a local array, 5.4 scope lost at a `yield`, 5.13, 5.14 |
| `oxpecker gen --run` on master, 300 programs the day parameter patterns were first drawn, 2026-12-20 | 5.3 computed key with a rest element; 5.15, read off the parser while reducing it |
| `oxpecker gen --run` and `oxpecker fuzz` at upstream `d98cf9da4e` (then target `master-next`) with three modes, 2026-12-22 and 23 | 5.16: the second interpreter's `Double` for an integer literal, its stack depth; no hard verdict of its own |
| `oxpecker fuzz`, the standard hour on upstream `d98cf9da4e` and on 1.9.2 with the census generators, 2026-12-29 | 5.3 array pattern with a default over a number; 5.5 the regexp, the array literal with empty slots and spreads, the Java list; 5.12 array spread of a number; 5.11 inside `Function(text)`. All five new files from the 1.9.2 hour; three of them also fail on upstream |
| `oxpecker fuzz`, the standard hour on master `a2b607f3c5` and on 1.9.2 with the line report's generators, 2026-12-31 | 5.4 a throw after an inner try/catch in a compiled generator; 5.3 a `yield` in the `finally` of a `try` with an object literal (seen once before, no file then); 5.8 `super` after a catch clause with a `let` (1.9.2). Of the 110 hard records, 28 had a signature no earlier campaign held: three are these new causes, 4 read directly (`++` at int32 twice, the spread of a number, a Java object's member order) and 20 after `oxpecker shrink` are written-up families (the `super` updates of 5.1 eleven times, `++` at int32 twice, `return()` into a yielding `finally` twice, the Proxy `has` trap twice, a BigInt in a number-typed local, continuations, Java types), and one did not show again once shrunk. The 82 records with a signature an earlier campaign held were not read again |
| `oxpecker fuzz` on master, 27-minute campaigns with parameter patterns and the compiled-code constructs, 2026-12-21 | 5.14 Symbol computed key with a rest element. The other signatures are not triaged: 36 of the 71 hard records of the first and 67 of the 102 of the second are the crash of 5.3's last row, one signature per generated method name |

Everything still under `tests/findings/` maps to a family above:

| record | family |
|---|---|
| `hard-ebd76c3473.js`, `hard.jsonl` #3 | 4.1 Proxy `has` |
| `hard-49b2af89f8.js`, `hard.jsonl` #2 and #5 | 5.1 computed super update |
| `hard-4bb37440c8.js`, `hard.jsonl` #4 | 3.1 direct recursive call (corrected, see §3.1) |
| `hard.jsonl` #1 (`Array.indexOf()`) | 5.5 Array generics |
| `soft.jsonl` #1 | 5.7 |
| `java-types.jsonl`, all 18 | 3.6 |

Nothing in the unsorted set is a new root cause. The fuzz loop's signature normalisation is
what keeps re-surfacing the old ones in new array shapes (`docs/upstream-crosscheck.md` §6.4);
bucketing by the first differing leaf rather than the elided context would make a campaign's
hard list read as root causes instead of variants.

## 7. What an upstream reader would want first

In rough order of how clear-cut the report is:

1. The five JVM-verifier crashes (§5.3): deterministic, tiny, stack trace names the method.
2. Proxy `has` before `get` (§4.1) and arrow `prototype` (§4.2): spec-clear, one-line repro each.
3. The `super` family (§5.1): four interpreter bugs in one icode path; Rhino already tags the
   related test262 case as interpreter-only, so the maintainers know the area.
4. `++` int32 wrap and `-0` (§3.2, §3.3): wrong numbers from ordinary code at top level.
5. BigInt in a typed local (§3.4): any `var b = -1n` inside a function throws compiled.
6. The spread-in-call crash (§5.5): the most likely of the engine crashes to hit real code.
7. The both-mode `NullPointerException`s and range crashes (§5.5), one issue each, labelled
   "Java Exception Leaking".
8. §3.1 as a comment on the existing #2407, with the `==` / `===` characterisation.

The Java-type split (§3.6) and the boxed `Double` identity (§3.5) are embedder-facing and
upstream has called the former by design; they are worth a note on #350 rather than new
issues.

## 7. The hour-long campaigns

Five `oxpecker fuzz` campaigns of an hour or more so far, same settings (five mutation steps
per round, `--p-new 0.2`, shrink budget 150 runs), the first four from an empty corpus; from 2026-11-01
`scripts/campaign.sh start` seeds a campaign with the previous one's corpus after `oxpecker cmin`. The 1.9.2 campaign was the
first with the lineage shrinker firing in the loop (it had been silenced by a known-signature
check that ran before the shrink; fixed the same day).

| | 2026-10-27, master `b95f75d`, seed 11 | 2026-10-28, master, seed 12 | 2026-10-28, Rhino 1.9.2, seed 15 | 2026-10-29, 1.9.2, three hours, no seed | 2026-11-01, 1.9.2, three hours, seeded |
|---|---|---|---|---|---|
| runs (each in both modes) | 7 343 | 7 275 | 7 038 | 16 393 | 21 275 |
| corpus entries | 4 517 | 4 227 | 4 928 | 7 333 | 1 032 seeded, 16 085 at the end |
| probes covered / total | 18 081 / 46 447 | 14 717 / 45 562 | 14 138 / 42 935 | 17 484 / 43 543 | 12 712 / 42 300 (understated, see below) |
| hard verdicts (continuations) | 609 (582) | 426 (357) | 285 (258) | 979 (839) | 1 351 |
| lineage cache misses | 58 % | 56 % | 61 % | 74 % | 91 % (rebuilt from the parent) |
| reproducers written | 3 | 5 | 6 | 6 (5 files) | 12 (11 files) |
| new root causes | 3.4 second form | 5.8 | 5.9 | 5.10, 5.5 Java array `__proto__` | 5.11 |
| kept under | `runs/` (not kept) | `runs/fuzz-2026-10-28/` | `runs/fuzz-2026-10-28-r192-1h/` | `runs/fuzz-2026-10-29-r192-3h/` | `runs/fuzz-2026-11-01-r192-3h-seeded/` |

What the reproducers were, per campaign, after triage with `oxpecker shrink` on each one and
on the first program per coarse signature in `findings/hard.jsonl`:

- **Seed 11 (master):** the relop bug (3.4 second form) hid under the known coarse signature
  `ok vs throw`; the three reproducers written were the super write-back (5.1) under
  value-dependent signatures.
- **Seed 12 (master):** 5.8 written and shrunk by the loop; one `-0` lost (3.3) printing an
  array; two super write-backs (5.1); one relop case whose probe referenced names the source
  shrinker had deleted. The five coarse signatures all shrank to 3.3, 3.4 and 5.1.
- **Seed 15 (1.9.2):** 5.9 written and shrunk by the loop (45 lines to three); two super
  write-backs (5.1) under Object and Array prototype shapes; three harness artefacts, not Rhino
  bugs: `J + 0` and `J + "x"` print the Java probe object's identity hash with text glued on,
  which the comparator's mask (a word boundary after the hash) let through. `JavaProbe` now
  prints a fixed string and the mask also covers array descriptors (`[I@…`) and glued text.
  The coarse signatures: `true vs false` is 3.3 under `Object.is`; `NegativeArraySizeException`
  is the string-doubling crash of 5.5; `ok vs throw` is 5.1's wrong receiver in a form where it
  shows as a missing `TypeError` (now in that regression).
- **Three hours (1.9.2):** throughput fell from 3.5 to 1.5 runs a second as the corpus grew
  (lineage cache misses, each a full replay of the entry's history; a miss now rebuilds from
  the parent's lineage). Of the six new signatures, three were known bugs in new shapes:
  5.1's wrong receiver (a `TypeError` interpreted, from `super.__proto__ <<= 0` over a
  `Float64Array`), 5.1's write-back, 3.4's BigInt local (shown as a missing trace step). The new
  ones: the Java array `__proto__` crash (5.5, shrunk by the loop to four lines) and, from a
  global array emptied after a warm-up loop, 5.10 (reduced by hand). The known-signature
  entries without a reproducer replay and shrink to known regressions too (the generator crash
  of 5.3, 3.2, 3.3, the `NativeJavaArray` form of the new 5.5 row). Since then a new finding's
  reproducer names the regressions it shares evidence with (`// Related:`, `oxpecker related`).
- **Three hours, seeded (1.9.2):** started from the previous campaign's corpus minimised to
  1 032 entries; 2.0 runs a second at the end, 30 % more runs than the unseeded campaign. The
  corpus grew to 16 085 entries because 71 % of runs were added: a JVM restart (the watchdog
  killing a runaway program) lost the harness's cumulative coverage, so every probe the next
  runs hit was new again, and the final 12 712 probes count only what the last JVM saw. The
  same restarts probably inflated the earlier campaigns' corpora. A restarted JVM now reloads the
  corpus's `coverage.exec`, saved after every corpus addition. Of the eleven reproducers, ten
  are known bugs: 5.1's write-back three times (`super.__proto__ ??=`, `||=`, `&&=`), 5.1's
  wrong receiver twice (`super.__proto__ +=` over an `Int8Array`), 3.2, 3.3, 3.4 twice
  (`var m = ~p` with a BigInt argument; a captured relop), and 5.6's continuations (`new
  Continuation()` compiled). The new one is 5.11, which the shrinker left at 24 lines.

### The hour-long campaign of 2026-11-17 (generator processes, a JVM per mode)

The first campaign on the faster loop (`--workers 5`, one JVM per mode, findings shrunk in
their own process; run through `scripts/profile_loop.py`, so engine262 did not judge the
findings), Rhino 1.9.2, seed 11, seeded with the 462-entry corpus of `runs/judge-2026-11-16/`.
Kept under `runs/fuzz-2026-11-17-perf-60m/` (`min/` has every reproducer after `oxpecker
shrink --budget 400`, `reduced/` the hand reductions).

| | 2026-11-17, 1.9.2, one hour, seeded |
|---|---|
| runs (each in both modes) | 136 197 (37.8 a second, steady over the hour) |
| corpus entries | 462 seeded, 1 732 at the end |
| Rhino covered | 58.8 % of lines, 49.8 % of branches, 58.2 % of methods (three-hour fresh campaign of 2026-11-02: 56 % and 47 %) |
| probes covered | 36 870 at the start, 44 027 at the end (the two JVMs' counts added up); 22 a minute in the last quarter, doubling the run would add about 2.5 % |
| hard verdicts (continuations) | 7 337 (6 020) |
| new findings | 40 (37 shrunk, 3 recorded as found); 51 signatures in `hard.jsonl` |
| reproducers written | 33 |
| new root causes | 5.5 `Date` assertion, 5.5 typed array from a 2^31 array; new forms of 5.8 and of 5.5's Java wrapper `__proto__` |

What the 33 reproducers and the 16 signatures without one were, after `oxpecker shrink` on
each (the two continuation signatures aside):

- **Known bugs in new shapes, 33:** 5.1's write-back eight times (`super.__proto__ ??=` and
  `||=` over an Object, Array, Date, RegExp, Math, WeakSet, Int8Array and Float64Array
  prototype); 5.1's wrong receiver five times (`super.length ||=` and `<<=` over an
  Int8Array, `super.__proto__ <<=` over a BigInt64Array, and `super.__proto__ +=` over a Java
  array twice, where the interpreter's wrong receiver reaches 5.5's `__proto__` crash); 3.4
  eight times (`~p`, `-p`, `v % v`, `0 < p` and `v < 2` with a BigInt, shown as a `TypeError` name,
  a missing trace step or a later statement not run); 3.3 four times; 3.2 three times; 5.10
  three times; 5.9 twice (`with` over a Java array and over `J`).
- **Known crashes, 4:** the generator `let` before `yield` (5.3), `TypedArray.set()` with no
  arguments, the string-doubling `NegativeArraySizeException` and
  `new Int8Array(2147483646)` running the JVM out of memory (all 5.5).
- **Continuations in a `try`, 4:** `new Continuation()` throws a catchable error compiled, so
  the `catch` runs and a later probe differs (5.6). The known-signature check does not see
  these, since the status is `ok` in both modes.
- **New, 4:** `new Date(-2147483648, -2147483648)` and a typed array from an array of length
  2^31 (both 5.5), `super` in a `with` block or a for-let body (5.8, second form),
  `J.echo("").__proto__` (5.5, fixed on master).
- **Harness artefacts, 4 signatures, not Rhino bugs:**
  - Three are the overload list in a Java method's source text (`function sum() {/* int
    sum(int[]) double sum(double[]) */}`) coming out in a different order in each mode. With a
    JVM per mode the two lists come from two JVMs, and Java does not fix the order reflection
    returns methods in. The shrunk programs do not show it, because it depends on the JVM, not
    the program. The canonicaliser should sort or mask that list before `--mode-jvms` is used
    for a real campaign.
  - One is `J.size(null)`: the harness's own Java method throws a `NullPointerException`,
    which the harness reports as a crash when the script does not catch it. Inside
    `try`/`catch` both modes agree.

**Judged on engine262 afterwards** (`oxpecker judge` on the 49 shrunk programs; in `oxpecker
fuzz` the shrink process judges each finding itself, and `scripts/profile_loop.py` now does
too when `judge/` is installed):

| label | count | what they are |
|---|---|---|
| compiled-wrong | 18 | 3.4 seven times, 3.3 four, 3.2 three, 5.10 three, the generator `let` crash of 5.3 |
| interpreted-wrong | 10 | 5.1: the write-back eight times, the wrong receiver twice |
| all-wrong | 3 | both modes crash where engine262 runs or throws a `TypeError`: the `Date` assertion, `TypedArray.set()`, `new Int8Array(2147483646)` |
| not-judged | 16 | 13 use Java (`J`), one continuations, two engine262 could not run (the 2^31-length array timed out after 60 s, the doubled string is too long for it) |
| inconclusive | 2 | two of the overload-order artefacts: in one JVM the modes agree |

Every judged label agrees with the family's "right" column in §2. Of the new regressions,
the `Date` crash is all-wrong, `super` in a `with` block compiled-wrong, and the other two are
not judged (timeout, Java). One shrunk program, `min/hard-e662570ac4.js` (3.4, a BigInt stored
into a number-typed local), replays as equal although the 260-line original still shows the
difference: `oxpecker shrink` kept a candidate that no longer reproduces, which needs looking
at.

Two lessons that repeat: exact signatures are too fine when the probe prints an object (every
prototype shape is a new signature for one bug) and too coarse when only the status differs
(unrelated compiled-mode throws share one), so the first program per signature in `hard.jsonl`
is what to read after a campaign; and a reproducer that prints a host object is a harness
question before it is a Rhino one.

### The generator campaigns of 2026-12-04 and 2026-12-07 (Rhino master)

Three hours of the campaign of 2026-11-17 ended at 59.8 % of Rhino's lines with the coverage
curve flat, because of what the generators wrote: a string was a method's receiver in 5 calls of
1 372 sampled programs, 60 of the 513 probed methods had typed parameters, no program made a
promise, a `DataView` or an `ArrayBuffer`, and a regexp literal reached a call that runs it in
0.3 % of programs. `docs/design-generation-layer.md` §26 has what was added. Measured on
master `4c3d79b`, each run 27 minutes from an empty corpus with seed 11, five generator
processes, a JVM per mode and the shrink process (kept under `runs/gen-cov-*`, not checked in):

| | main `43771ba` | builtin generators | and the runtime constructs, rare-probe energy | and one compiled program in four through class files |
|---|---|---|---|---|
| lines | 50.0 % (25 785 of 51 528) | 56.2 % | 58.0 % | 58.5 % |
| branches | 43.3 % | 50.3 % | 52.0 % | 52.1 % |
| runs | 62 947 (38.9 a second) | 52 284 (32.3) | 52 096 (32.2) | 49 009 (29.6) |
| corpus entries | 1 622 | 2 043 | 2 235 | 2 087 |
| `optimizer.ClassCompiler`, lines never run | 211 of 211 | 211 | 211 | 30 |

One run each: the run-to-run spread was not measured, so differences of a point between
neighbouring columns are indications. Master's total includes code the harness cannot reach
(a second interpreter, source maps, CommonJS: several thousand lines never loaded). Lines never run, main against the last column (nested
classes included):

| class | main | all steps | of |
|---|---|---|---|
| `regexp.NativeRegExp` | 1 476 | 577 | 2 605 |
| `NativeString` | 524 | 57 | 767 |
| `NativePromise` | 506 | 85 | 527 |
| `NativeDate` | 253 | 98 | 1 047 |
| `typedarrays.NativeDataView` | 205 | 28 | 235 |
| `regexp.UnicodeProperties` | 205 | 49 | 205 |
| `optimizer.ClassCompiler` | 211 | 30 | 211 |
| `optimizer.BodyCodegen` | 585 | 398 | 2 636 |
| `NativeProxy` | 264 | 141 | 454 |
| `NativeGlobal` | 157 | 47 | 365 |
| `CodeGenerator` | 277 | 168 | 1 224 |
| `ScriptRuntime` | 827 | 717 | 2 777 |
| `Interpreter` | 673 | 585 | 2 249 |
| `ScriptableObject` | 571 | 534 | 1 114 |

**What Rhino got wrong**, each checked by hand on 1.9.2 and on master `4c3d79b`:

- Two regressions: `padStart` with a length of 2^53 (§5.5) and the interpreted object spread
  of a number (§5.12).
- A regexp literal in a script compiled ahead of time fails. `ClassCompiler.compileToClassFiles`
  is what `jsc` uses; run through Rhino's own hook (`OptRuntime.main`), such a script throws
  `NullPointerException` ("this.re" is null) at its first regexp literal, because the generated
  `_reInit` that fills the table of compiled regexps is called by `Codegen.defineClass` for a
  script compiled in memory and by nothing for class files. `harness-java/tools/Jsc.java` shows
  it with Rhino's classes alone and `tests/test_harness.py` runs it. The harness's class-file
  path calls `_reInit` and `_qInit` itself; with that, 150 generated programs gave the same
  compiled outcome through class files as through `compileString`.
- The optional call of a computed member throws where it should be skipped: `o["g"]?.()` is a
  `TypeError` ("Cannot find function g.") while `o.g?.()` is `undefined`, and `u?.["g"]()` on
  an undefined `u` is a `TypeError` too. Both modes agree, so there is no regression file; the
  generator that writes the form wraps it in a `try`.
- Three regexps the specification allows are rejected as a `SyntaxError`, in both modes: a
  named backreference to a group nested in another group (`((?<a>x))\k<a>`, "Invalid named
  capture referenced"; before its group or inside it is accepted), the class `[\u0391-\u03C9]`
  under the `i` flag ("invalid range in character class"; without `i` it compiles), and a
  quantifier over a group that holds a lookaround (`(?:(?=a)b)*` under `u`, `(?:(?<=a)b)+`
  under any flags: "Invalid quantifier"). `il.regexp.render` avoids all three, so they are
  recorded here and nowhere else. On 1.9.2 the flags `u` and `i` cannot be combined.

**Triaged since.** The three campaigns with the new generators reported 17, 21 and 20 new
findings while they ran; their `hard.jsonl` and `soft.jsonl` hold more, 27, 31 and 30 hard
signatures and 7, 7 and 5 soft ones, which are 48 different hard signatures and 9 soft ones
over the three (31 and 7 of them also among the hour-long campaign's below). Each was re-run
on master and on 1.9.2 with the harness as it is now, the ones over a thousand characters
shrunk with `oxpecker shrink`, and whatever was not plainly a known family reduced by hand.

| the 48 hard signatures | signatures |
|---|---|
| new, four causes: compiled strictness not restored after a throw, master (§5.14, 1); the Java map iterator prototype, master (§5.14, 1); `super` in a `catch` clause (§5.8, 1); `return()` in a `yield*` into a `finally` that yields (§5.13, 2) | 5 |
| the harness's own, both fixed: a host method's exception as an engine crash, the timeout in a promise job as an interpreter crash | 2 |
| not a hard finding when re-run (the modes agree but for Java types): the order of the members of the harness's `J` | 1 |
| BigInt in a number-typed local (§3.4) | 8 |
| rest parameter of a direct-call target (§5.10), two through an optional call `f?.()`, one through a spread of the rest parameter | 5 |
| interpreted object spread of a number (§5.12) | 4 |
| Proxy `has` on a read (§4.1) | 3 |
| `return()` into a `finally` that yields (§5.13, first form) | 3 |
| continuations (§5.6) | 3 |
| `++` wrapping at int32 (§3.2) | 2 |
| the block scope lost at a `yield` after a try/catch (§5.4) | 1 |
| "bad local variable type" (§5.3): a `yield` in the `finally` of a try/catch whose `try` holds an object literal with a method | 1 |
| `this` under continuations on master (§5.14) | 1 |
| crashes in both modes already in §5.5: `padStart`, string doubling (here `f += f` on a function), `Array.splice()` without arguments, the string iterator prototype (twice, once through `Object.groupBy`), a spread the code generators do not know (here as a statement in a block), the `Date` assertion, a Java array's `__proto__`, the Proxy descriptor | 9 |

| the 9 soft signatures | signatures |
|---|---|
| a known family seen as a timeout: `++` wrapping at int32 makes a compiled loop endless (§3.2); compiled code throws for a BigInt where the interpreter runs on into the limit (§3.4); compiled code stops at the lost scope of §5.4 where the interpreter runs on into the limit | 3 |
| continuations (§5.6), one in an unbounded recursion | 2 |
| the message of a number that is not a function (§5.7) | 1 |
| the instruction limit alone: compiled code counts more instructions for the same loop of closures, and the modes agree with a larger limit | 1 |
| not reproduced: a wall-clock timeout (the modes agree but for Java types), and a timeout in both modes (a native loop over an array of length 2^32 - 2, which the watchdog ends) | 2 |

Four regressions were added for the new causes. Two things the tables rest on and do not
show: a signature is coarse, so a signature shared with the hour-long campaign was read again
here and not taken over; and the shrinker keeps the coarse verdict, so one shrunk program had
moved to another cause (BigInt, §3.4) than the one its 5 000 characters were recorded for,
which was read in the original and is BigInt as well. Still not read: run alone over 60 seeds
on master, `generator_protocol` gave a hard verdict three times and `proxy_operations` an
engine crash twice.

### The hour-long generator campaign of 2026-12-08 (Rhino master)

The last configuration of the table above (every step, one compiled program in four through
class files, seed 11, an empty corpus, five generator processes), for 60 minutes instead of
27, kept under `runs/gen-cov-d60-new`:

| | 27 minutes | 60 minutes |
|---|---|---|
| lines | 58.5 % | 59.2 % (30 510 of 51 528) |
| branches | 52.1 % | 53.3 % |
| programs | 49 009 (29.6 a second) | 95 299 (26.4) |
| corpus entries | 2 087 | 2 254 |

Twice the time bought 0.7 of a point of lines: this generator set is near its plateau at an
hour. Without the packages the harness cannot reach (CommonJS, serialization, the debugger) it
is 60.0 % of lines.

**All 49 hard signatures were read**, each re-run on master (all 49 reproduce) and on 1.9.2,
the long ones shrunk with `oxpecker shrink` and the new-looking ones reduced by hand.

| | signatures |
|---|---|
| new, five causes: `return()` into a `finally` that yields (§5.13, 3), `this` under continuations on master (§5.14, 4), a compiled generator's block scope lost at a `yield` after a try/catch (§5.4, 2; first taken for master-only), a typed array from the array iterator prototype on master (§5.14, 1), `apply` with an array from a local into a rest parameter (§5.2, 1) | 11 |
| the harness's own | 1 |
| `++` wrapping at int32 (§3.2) | 5 |
| BigInt in a number-typed local (§3.4), one through the new `--o[k]` | 6 |
| Proxy `has` on a read (§4.1), two through `proxy.g **= v` | 4 |
| rest parameter of a direct-call target (§5.10) | 3 |
| interpreted object spread of a number (§5.12) | 4 |
| Java `Integer` against `Double` (§3.6) | 2 |
| crashes in both modes already in §5.5 or §5.3 (the `Date` assertion, string doubling, a Java array's `__proto__` twice, `padStart`, the string iterator prototype, `typedArray.set()`, "bad local variable type", the Proxy descriptor, `repeat` out of memory) | 10 |
| continuations (§5.6) | 3 |

The loop counted the known ones as new because a campaign on master starts with an empty known
set. Five regressions were added for the new causes.

**The harness's own, fixed since:** when the instruction limit fired while the harness drained
the promise jobs, the interpreted outcome was a crash (`IllegalStateException:
InvocationTargetException` out of `RhinoCompat.drainMicrotasks`, which calls Rhino
reflectively) where the compiled one was a timeout. It needs a program that asks for
continuations (the reproducer names `__pause` in a function never called): Rhino runs the
jobs itself when a top-level call ends, which is where the compiled mode's limit fired, but
not after `executeScriptWithContinuations`, so the interpreter's jobs ran in the harness's
own drain, where nothing unwrapped the exception. `drainMicrotasks` now rethrows the
cause, and whatever a job throws is classified as it is for the body
(`test_budget_timeout_during_promise_jobs_in_both`). Seen while writing that test and not
fixed: a thenable that resolves with itself from a `then` without a branch
(`then(resolve) { resolve(t); }`) queues jobs without end and is never stopped by the
instruction limit, in either mode on either target; the watchdog ends it after the wall limit
and the JVM is restarted. With a loop in the `then` the limit fires.

**The 10 soft signatures, all read since**, re-run on both targets with the default
instruction limit and with twenty times it:

| | signatures |
|---|---|
| a known family seen as a timeout: `++` wrapping at int32 makes a compiled loop endless (§3.2); compiled code throws for a BigInt where the interpreter runs on into the limit (§3.4); the interpreter's `InternalError` of §5.13's second form where compiled code runs on into the limit | 3 |
| continuations (§5.6) | 2 |
| Java `Integer` against `Double` only, when re-run (§3.6) | 2 |
| the message of a number that is not a function (§5.7) | 1 |
| unbounded recursion through a Proxy trap: the interpreter's frame limit is an error the script's `try` catches, compiled code's Java stack overflow is not | 1 |
| a timeout in both modes when re-run (the watchdog) | 1 |

None is a new cause.
