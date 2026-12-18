"""Promises: construction, reactions, chains, thenables and the combinators.

The harness runs the job queue after the script (ModeRunner drains the microtasks) and probes
made inside a reaction are part of the trace, so the order in which reactions run, which the
specification fixes, is compared between the modes. The targets have no `async`/`await`; this is
the API alone. In the campaign of 2026-11-17 no program constructed a promise."""

from __future__ import annotations

from hypothesis import strategies as st

from ..builder import Builder
from ..environment import PROMISE, Builtins, Keys, Methods
from ..ops import Parameters
from ..program import Var
from ..strategies import generator, instance, instance_maker, maybe, pick, variable
from ..types import ANY, FUNCTION, PRIMITIVE

COMBINATORS = ("PROMISE_CTOR_ALL", "PROMISE_CTOR_ALL_SETTLED", "PROMISE_CTOR_RACE", "PROMISE_CTOR_ANY")


def _promise(b: Builder) -> Var:
    return b.builtin(Builtins.PROMISE)


@st.composite
def reaction(draw, b: Builder) -> Var:
    """A callback for `then`, `catch` or `finally`: it probes (so the trace shows when it ran and
    with what), then returns its argument or another value, throws, returns a promise, or
    returns nothing."""
    with b.plain_function(Parameters(1), types=[ANY]) as (f, (x,)):
        b.probe()
        kind = draw(st.integers(0, 6))
        if kind <= 1:
            b.do_return(x)
        elif kind == 2:
            b.do_return(pick(draw, b.visible()))
        elif kind == 3:
            b.throw(x if draw(st.booleans()) else pick(draw, b.visible()))
        elif kind == 4:
            b.do_return(b.call_method(_promise(b), Methods.PROMISE_CTOR_RESOLVE, [x]))
        elif kind == 5:
            b.do_return(b.call_method(_promise(b), Methods.PROMISE_CTOR_REJECT, [x]))
    return f


@st.composite
def settled(draw, b: Builder) -> Var:
    """`Promise.resolve(v)` or `Promise.reject(v)` of a visible value."""
    m = Methods.PROMISE_CTOR_REJECT if draw(maybe(0.3)) else Methods.PROMISE_CTOR_RESOLVE
    return b.call_method(_promise(b), m, [draw(variable(b))])


@instance_maker(PROMISE)
@generator("promise_settled", family="api", weight=3, produces=PROMISE)
@st.composite
def promise_settled(draw, b: Builder) -> Var:
    """`Promise.resolve(value)` or `Promise.reject(value)`. Opens no block, so it is what a
    generator asking for a promise gets when none is visible, at any nesting depth."""
    return b.declare(draw(settled(b)))


@generator("promise", family="api", weight=6, produces=PROMISE, block=True)
@st.composite
def promise(draw, b: Builder) -> Var:
    """`new Promise(executor)`: the executor resolves, rejects, does both, throws, or resolves
    with another promise."""
    with b.plain_function(Parameters(2), types=[FUNCTION, FUNCTION]) as (executor, (resolve, reject)):
        kind = draw(st.integers(0, 6))
        value = draw(variable(b))
        if kind <= 2:
            b.call_function(resolve, [value])
        elif kind == 3:
            b.call_function(reject, [value])
        elif kind == 4:
            b.call_function(resolve, [value])
            b.call_function(reject, [draw(variable(b))])
        elif kind == 5:
            b.throw(value)
        else:
            b.call_function(resolve, [draw(settled(b))])
    return b.declare(b.construct(_promise(b), [executor]))


@generator("promise_then", family="api", weight=10, inputs=(PROMISE,), block=True)
@st.composite
def promise_then(draw, b: Builder, p: Var) -> Var:
    """`p.then(f)`, `p.then(f, g)`, `p.catch(g)` or `p.finally(h)` with probing callbacks."""
    p = draw(instance(b, p, PROMISE))
    kind = draw(st.integers(0, 4))
    if kind <= 1:
        return b.declare(b.call_method(p, Methods.PROMISE_THEN, [draw(reaction(b))]))
    if kind == 2:
        return b.declare(b.call_method(p, Methods.PROMISE_THEN, [draw(reaction(b)), draw(reaction(b))]))
    if kind == 3:
        return b.declare(b.call_method(p, Methods.PROMISE_CATCH, [draw(reaction(b))]))
    return b.declare(b.call_method(p, Methods.PROMISE_FINALLY, [draw(reaction(b))]))


@generator("promise_chain", family="api", weight=4, inputs=(PROMISE,), block=True)
@st.composite
def promise_chain(draw, b: Builder, p: Var) -> Var:
    """Two to four reactions chained on one promise, and a second chain started beside it, so
    the interleaving of the two chains' jobs shows in the trace."""
    p = draw(instance(b, p, PROMISE))
    other = draw(settled(b))
    for _ in range(draw(st.integers(2, 4))):
        m = draw(st.sampled_from((Methods.PROMISE_THEN, Methods.PROMISE_THEN, Methods.PROMISE_CATCH, Methods.PROMISE_FINALLY)))
        p = b.call_method(p, m, [draw(reaction(b))])
        if draw(st.booleans()):
            other = b.call_method(other, Methods.PROMISE_THEN, [draw(reaction(b))])
    b.declare(other)
    return b.declare(p)


@generator("thenable", family="api", weight=3, block=True)
@st.composite
def thenable(draw, b: Builder) -> Var:
    """An object with a `then` method, adopted by `Promise.resolve` or returned from a reaction:
    the promise machinery calls `then` in a job of its own."""
    with b.object_literal() as lit:
        with lit.method(Keys.THEN, Parameters(2)) as (_this, (resolve, reject)):
            b.probe()
            kind = draw(st.integers(0, 3))
            value = draw(variable(b, PRIMITIVE))     # not the thenable itself: resolving with it never settles
            if kind <= 1:
                b.call_function(resolve, [value])
            elif kind == 2:
                b.call_function(reject, [value])
            else:
                b.throw(value)
    obj = lit.result
    p = b.call_method(_promise(b), Methods.PROMISE_CTOR_RESOLVE, [obj])
    return b.declare(b.call_method(p, Methods.PROMISE_THEN, [draw(reaction(b)), draw(reaction(b))]))


@generator("promise_combinator", family="api", weight=5, block=True)
@st.composite
def promise_combinator(draw, b: Builder) -> Var:
    """`Promise.all / allSettled / race / any` over an array of promises and plain values, with a
    reaction on the result; or `Promise.withResolvers()` / `Promise.try(f)` where the target has them."""
    extra = [m for m in (Methods.get("PROMISE_CTOR_WITH_RESOLVERS"), Methods.get("PROMISE_CTOR_TRY")) if m is not None]
    if extra and draw(maybe(0.2)):
        m = pick(draw, extra)
        if m is Methods.get("PROMISE_CTOR_TRY"):
            return b.declare(b.call_method(_promise(b), m, [draw(reaction(b)), draw(variable(b))]))
        record = b.declare(b.call_method(_promise(b), m, []))
        p = b.call_method(b.get_property(record, Keys.PROMISE), Methods.PROMISE_THEN, [draw(reaction(b)), draw(reaction(b))])
        settle = b.get_property(record, Keys.REJECT if draw(maybe(0.3)) else Keys.RESOLVE)
        b.call_function(settle, [draw(variable(b))])
        return b.declare(p)
    members = []
    for kind in draw(st.lists(st.integers(0, 3), min_size=0, max_size=4)):
        if kind == 0:
            members.append(draw(variable(b)))
        elif kind == 1:
            members.append(draw(variable(b, PROMISE)))
        else:
            members.append(draw(settled(b)))
    m = Methods[draw(st.sampled_from(COMBINATORS))]
    all_ = b.call_method(_promise(b), m, [b.create_array(members)])
    return b.declare(b.call_method(all_, Methods.PROMISE_THEN, [draw(reaction(b)), draw(reaction(b))]))
