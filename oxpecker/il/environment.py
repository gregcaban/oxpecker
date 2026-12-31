# The registry shape follows Fuzzilli's JavaScriptEnvironment.swift (Copyright 2019-2025 Google
# LLC, Apache License 2.0; commit be2811d00282320381fc8007d64873745772011d): object groups with
# typed properties and method signatures, builtins registered with types. The data comes from
# oxpecker's own probe of Rhino (environment/capabilities/TARGET.json) plus the hand-typed overlay below.
# See THIRD_PARTY_NOTICES.md and docs/licenses/Apache-2.0.txt.
"""Typed registries of what Rhino exposes: builtins, property keys, methods, value pools.

Generators never name a builtin, key or method by string; they use the attributes of `Builtins`,
`Keys` and `Methods`. The lifter is the only reader of `.name`. `oxpecker probe` refreshes the
table; `tests/il/test_environment.py` checks the overlay against it."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

from .. import environment as probe
from .. import targets
from .types import (
    ANY,
    ARRAY,
    BIGINT,
    BOOLEAN,
    FLOAT,
    FUNCTION,
    INTEGER,
    NULL,
    NUMBER,
    OBJECT,
    STRING,
    SYMBOL,
    UNDEFINED,
    Key,
    KeyKind,
    Param,
    ParamMode,
    Signature,
    Type,
)


# ------------------------------------------------------------------------------- entries
@dataclass(frozen=True, slots=True)
class Builtin:
    name: str                              # the global binding; spelled by the lifter only
    type: Type                             # what LoadBuiltin gives
    constructs: Type | None = None         # type of `new B(...)`, if constructible
    calls: Type | None = None              # type of `B(...)`, if callable
    signature: Signature | None = None     # parameters of the call/construct
    group: str | None = None               # the instance group this constructor makes

    def __repr__(self) -> str:
        return f"Builtin({self.name!r})"

    def _repr_pretty_(self, p, cycle) -> None:    # Hypothesis prints dataclasses field by field unless told otherwise
        p.text(repr(self))


@dataclass(frozen=True, slots=True)
class Method:
    receiver: str                          # group name of the receiver ("Array", "Math", "ArrayCtor", "J")
    name: str
    arity: int = 0
    params: tuple[Type, ...] = ()          # the first overload (empty when untyped, or when it takes nothing)
    returns: Type = ANY
    overloads: tuple[tuple[Type, ...], ...] = ()   # every typed parameter list; empty: nothing is known

    @property
    def typed(self) -> bool:
        return bool(self.overloads)

    def __repr__(self) -> str:
        return f"Method({self.receiver + '.' + self.name!r})"

    def _repr_pretty_(self, p, cycle) -> None:    # Hypothesis prints dataclasses field by field unless told otherwise
        p.text(repr(self))


RHINO_TABLE_PATH: Path = probe.CACHE


def _snake(name: str) -> str:
    s = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)
    return s.replace("__", "_").upper()


_ATTR_OVERRIDES = {"isNaN": "IS_NAN", "NaN": "NAN", "isFinite": "IS_FINITE", "isXMLName": "IS_XML_NAME",
                   "escape": "ESCAPE", "unescape": "UNESCAPE", "encodeURI": "ENCODE_URI", "decodeURI": "DECODE_URI",
                   "encodeURIComponent": "ENCODE_URI_COMPONENT", "decodeURIComponent": "DECODE_URI_COMPONENT"}


def attr_name(name: str) -> str:
    return _ATTR_OVERRIDES.get(name) or _snake(name).strip("_")


def _is_identifier(name: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z_$][A-Za-z0-9_$]*", name))


# ------------------------------------------------------------------------------- overlay
# Facts the probe cannot see. Keys are "Group" for constructors/namespaces, "Group.method" for
# prototype methods, "GroupCtor.method" for statics. A test checks every key against the table.
_CTOR = "Ctor"
_TYPED_ARRAYS = ("Int8Array", "Uint8Array", "Uint8ClampedArray", "Int16Array", "Uint16Array", "Int32Array",
                 "Uint32Array", "Float16Array", "Float32Array", "Float64Array", "BigInt64Array", "BigUint64Array")
_ERRORS = ("Error", "EvalError", "RangeError", "ReferenceError", "SyntaxError", "TypeError", "URIError",
           "InternalError", "AggregateError")

GLOBAL_TYPES: dict[str, Type] = {
    "NaN": FLOAT, "Infinity": FLOAT, "undefined": UNDEFINED,
    "Math": Type.object("Math"), "JSON": Type.object("JSON"), "Reflect": Type.object("Reflect"),
}
# instance group a constructor makes (default: its own name)
INSTANCE_GROUP: dict[str, str] = {ta: "TypedArray" for ta in _TYPED_ARRAYS}
NOT_CONSTRUCTIBLE = frozenset({"Symbol", "BigInt"})      # callable constructors that throw on `new`
# Instances that are not plain objects: a NativeContinuation is a callable (BaseFunction).
INSTANCE_TYPE: dict[str, Type] = {"Continuation": Type.function(group="Continuation")}
CALLS: dict[str, Type] = {                     # `B(...)` for callable constructors and functions
    "String": STRING, "Number": NUMBER, "Boolean": BOOLEAN, "BigInt": BIGINT, "Symbol": SYMBOL,
    "Array": ARRAY, "Object": OBJECT, "RegExp": Type.object("RegExp"), "Date": STRING,
    "parseInt": NUMBER, "parseFloat": NUMBER, "isNaN": BOOLEAN, "isFinite": BOOLEAN,
    "encodeURI": STRING, "decodeURI": STRING, "encodeURIComponent": STRING, "decodeURIComponent": STRING,
    "escape": STRING, "unescape": STRING, "eval": ANY,
    **{e: Type.object(e) for e in _ERRORS},
}
RETURNS: dict[str, Type] = {                   # method result types
    "Array.push": INTEGER, "Array.pop": ANY, "Array.shift": ANY, "Array.unshift": INTEGER, "Array.map": ARRAY,
    "Array.filter": ARRAY, "Array.slice": ARRAY, "Array.concat": ARRAY, "Array.join": STRING, "Array.indexOf": INTEGER,
    "Array.includes": BOOLEAN, "Array.reverse": ARRAY, "Array.sort": ARRAY, "Array.flat": ARRAY, "Array.fill": ARRAY,
    "Array.splice": ARRAY, "Array.forEach": UNDEFINED, "Array.reduce": ANY, "Array.some": BOOLEAN, "Array.every": BOOLEAN,
    "Array.find": ANY, "Array.findIndex": INTEGER, "Array.keys": OBJECT, "Array.values": OBJECT, "Array.entries": OBJECT,
    "Array.at": ANY, "Array.toString": STRING, "Array.lastIndexOf": INTEGER,
    "String.charAt": STRING, "String.charCodeAt": NUMBER, "String.codePointAt": NUMBER, "String.concat": STRING,
    "String.indexOf": INTEGER, "String.lastIndexOf": INTEGER, "String.slice": STRING, "String.substring": STRING,
    "String.substr": STRING, "String.toUpperCase": STRING, "String.toLowerCase": STRING, "String.trim": STRING,
    "String.split": ARRAY, "String.replace": STRING, "String.replaceAll": STRING, "String.repeat": STRING,
    "String.padStart": STRING, "String.padEnd": STRING, "String.includes": BOOLEAN, "String.startsWith": BOOLEAN,
    "String.endsWith": BOOLEAN, "String.normalize": STRING, "String.at": STRING, "String.localeCompare": INTEGER,
    "String.match": ANY, "String.search": INTEGER, "String.toString": STRING, "String.valueOf": STRING,
    "Number.toString": STRING, "Number.toFixed": STRING, "Number.toPrecision": STRING, "Number.toExponential": STRING,
    "Number.valueOf": NUMBER,
    "Boolean.valueOf": BOOLEAN, "Boolean.toString": STRING,
    "Object.hasOwnProperty": BOOLEAN, "Object.toString": STRING, "Object.valueOf": ANY, "Object.isPrototypeOf": BOOLEAN,
    "Object.propertyIsEnumerable": BOOLEAN,
    "Map.get": ANY, "Map.set": Type.object("Map"), "Map.has": BOOLEAN, "Map.delete": BOOLEAN, "Map.clear": UNDEFINED,
    "Map.keys": OBJECT, "Map.values": OBJECT, "Map.entries": OBJECT, "Map.forEach": UNDEFINED,
    "Set.add": Type.object("Set"), "Set.has": BOOLEAN, "Set.delete": BOOLEAN, "Set.clear": UNDEFINED, "Set.values": OBJECT,
    "WeakMap.get": ANY, "WeakMap.set": Type.object("WeakMap"), "WeakMap.has": BOOLEAN, "WeakSet.add": Type.object("WeakSet"),
    "WeakSet.has": BOOLEAN,
    "RegExp.test": BOOLEAN, "RegExp.exec": ANY, "RegExp.toString": STRING,
    "Function.call": ANY, "Function.apply": ANY, "Function.bind": FUNCTION, "Function.toString": STRING,
    "Date.getTime": NUMBER, "Date.toISOString": STRING, "Date.valueOf": NUMBER, "Date.getFullYear": INTEGER,
    "TypedArray.subarray": Type.object("TypedArray"), "TypedArray.slice": Type.object("TypedArray"), "TypedArray.join": STRING,
    "TypedArray.indexOf": INTEGER, "TypedArray.includes": BOOLEAN, "TypedArray.fill": Type.object("TypedArray"),
    "TypedArray.set": UNDEFINED, "TypedArray.at": ANY,
    "ArrayBuffer.slice": Type.object("ArrayBuffer"),
    "Symbol.toString": STRING, "Symbol.valueOf": SYMBOL,
    "BigInt.toString": STRING, "BigInt.valueOf": BIGINT,
    "Error.toString": STRING,
    "Promise.then": Type.object("Promise"), "Promise.catch": Type.object("Promise"), "Promise.finally": Type.object("Promise"),
    # statics
    "ArrayCtor.isArray": BOOLEAN, "ArrayCtor.from": ARRAY, "ArrayCtor.of": ARRAY,
    "ObjectCtor.keys": ARRAY, "ObjectCtor.values": ARRAY, "ObjectCtor.entries": ARRAY, "ObjectCtor.assign": OBJECT,
    "ObjectCtor.freeze": OBJECT, "ObjectCtor.seal": OBJECT, "ObjectCtor.preventExtensions": OBJECT,
    "ObjectCtor.isFrozen": BOOLEAN, "ObjectCtor.isSealed": BOOLEAN, "ObjectCtor.isExtensible": BOOLEAN,
    "ObjectCtor.getPrototypeOf": ANY, "ObjectCtor.setPrototypeOf": OBJECT, "ObjectCtor.create": OBJECT,
    "ObjectCtor.defineProperty": OBJECT, "ObjectCtor.getOwnPropertyNames": ARRAY, "ObjectCtor.getOwnPropertyDescriptor": ANY,
    "ObjectCtor.is": BOOLEAN, "ObjectCtor.fromEntries": OBJECT,
    "NumberCtor.isInteger": BOOLEAN, "NumberCtor.isSafeInteger": BOOLEAN, "NumberCtor.isNaN": BOOLEAN,
    "NumberCtor.isFinite": BOOLEAN, "NumberCtor.parseInt": NUMBER, "NumberCtor.parseFloat": NUMBER,
    "StringCtor.fromCharCode": STRING, "StringCtor.fromCodePoint": STRING, "StringCtor.raw": STRING,
    "SymbolCtor.for": SYMBOL, "SymbolCtor.keyFor": ANY,
    "BigIntCtor.asIntN": BIGINT, "BigIntCtor.asUintN": BIGINT,
    "JSON.stringify": ANY, "JSON.parse": ANY,
    "Reflect.get": ANY, "Reflect.set": BOOLEAN, "Reflect.has": BOOLEAN, "Reflect.ownKeys": ARRAY, "Reflect.apply": ANY,
    "Reflect.construct": OBJECT, "Reflect.getPrototypeOf": ANY, "Reflect.setPrototypeOf": BOOLEAN,
    "Reflect.defineProperty": BOOLEAN, "Reflect.deleteProperty": BOOLEAN, "Reflect.getOwnPropertyDescriptor": ANY,
    "DateCtor.now": NUMBER,
}
_MATH_NUMBER = ("abs", "acos", "acosh", "asin", "asinh", "atan", "atanh", "atan2", "ceil", "cbrt", "expm1", "cos",
                "cosh", "exp", "floor", "fround", "hypot", "log", "log1p", "log2", "log10", "max", "min", "pow",
                "random", "round", "sign", "sin", "sinh", "sqrt", "tan", "tanh", "trunc")
RETURNS.update({f"Math.{m}": NUMBER for m in _MATH_NUMBER})
RETURNS.update({"Math.imul": INTEGER, "Math.clz32": INTEGER})
REGEXP = Type.object("RegExp")
DATE = Type.object("Date")
PROMISE = Type.object("Promise")
TYPED_ARRAY = Type.object("TypedArray")
DATA_VIEW = Type.object("DataView")
ARRAY_BUFFER = Type.object("ArrayBuffer")
MAP = Type.object("Map")
SET = Type.object("Set")
_DATE_PARTS = ("Date", "Day", "FullYear", "Hours", "Milliseconds", "Minutes", "Month", "Seconds")
_DATE_STRINGS = ("toDateString", "toGMTString", "toISOString", "toLocaleDateString", "toLocaleString", "toLocaleTimeString",
                 "toSource", "toString", "toTimeString", "toUTCString")
_DATA_VIEW_NUMBERS = ("Float16", "Float32", "Float64", "Int16", "Int32", "Int8", "Uint16", "Uint32", "Uint8")
_DATA_VIEW_BIGINTS = ("BigInt64", "BigUint64")
_STRING_TO_STRING = ("anchor", "big", "blink", "bold", "fixed", "fontcolor", "fontsize", "italics", "link", "small", "strike",
                     "sub", "sup", "toLocaleLowerCase", "toLocaleUpperCase", "toSource", "toWellFormed", "trimEnd", "trimLeft",
                     "trimRight", "trimStart")
_TYPED_ARRAY_SAME = ("copyWithin", "filter", "map", "reverse", "sort", "toReversed", "toSorted", "with")
_ARRAY_CALLBACKS = ("every", "filter", "find", "findIndex", "findLast", "findLastIndex", "flatMap", "forEach", "map", "some")
_SET_ALGEBRA = ("difference", "intersection", "symmetricDifference", "union")
_SET_TESTS = ("isDisjointFrom", "isSubsetOf", "isSupersetOf")
RETURNS.update({f"Date.get{u}{part}": INTEGER for part in _DATE_PARTS for u in ("", "UTC")})
RETURNS.update({f"Date.set{u}{part}": NUMBER for part in _DATE_PARTS for u in ("", "UTC") if part != "Day"})
RETURNS.update({f"Date.{m}": STRING for m in _DATE_STRINGS})
RETURNS.update({"Date.getTimezoneOffset": INTEGER, "Date.getYear": INTEGER, "Date.setTime": NUMBER, "Date.setYear": NUMBER,
                "Date.toJSON": ANY, "DateCtor.UTC": NUMBER, "DateCtor.parse": NUMBER})
RETURNS.update({f"DataView.get{t}": NUMBER for t in _DATA_VIEW_NUMBERS})
RETURNS.update({f"DataView.get{t}": BIGINT for t in _DATA_VIEW_BIGINTS})
RETURNS.update({f"DataView.set{t}": UNDEFINED for t in _DATA_VIEW_NUMBERS + _DATA_VIEW_BIGINTS})
RETURNS.update({f"String.{m}": STRING for m in _STRING_TO_STRING})
RETURNS.update({"String.matchAll": OBJECT, "String.isWellFormed": BOOLEAN, "String.equals": BOOLEAN,
                "String.equalsIgnoreCase": BOOLEAN})
RETURNS.update({f"TypedArray.{m}": TYPED_ARRAY for m in _TYPED_ARRAY_SAME})
RETURNS.update({"TypedArray.every": BOOLEAN, "TypedArray.some": BOOLEAN, "TypedArray.find": ANY, "TypedArray.findLast": ANY,
                "TypedArray.findIndex": INTEGER, "TypedArray.findLastIndex": INTEGER, "TypedArray.forEach": UNDEFINED,
                "TypedArray.lastIndexOf": INTEGER, "TypedArray.reduce": ANY, "TypedArray.reduceRight": ANY,
                "TypedArray.keys": OBJECT, "TypedArray.values": OBJECT, "TypedArray.entries": OBJECT,
                "TypedArray.toString": STRING, "TypedArray.toLocaleString": STRING})
RETURNS.update({"Array.copyWithin": ARRAY, "Array.findLast": ANY, "Array.findLastIndex": INTEGER, "Array.flatMap": ARRAY,
                "Array.reduceRight": ANY, "Array.toLocaleString": STRING, "Array.toReversed": ARRAY, "Array.toSorted": ARRAY,
                "Array.toSource": STRING, "Array.toSpliced": ARRAY, "Array.with": ARRAY})
RETURNS.update({f"Set.{m}": SET for m in _SET_ALGEBRA})
RETURNS.update({f"Set.{m}": BOOLEAN for m in _SET_TESTS})
RETURNS.update({"Set.forEach": UNDEFINED, "Set.keys": OBJECT, "Set.entries": OBJECT, "WeakMap.delete": BOOLEAN,
                "WeakSet.delete": BOOLEAN, "MapCtor.groupBy": MAP, "ObjectCtor.groupBy": OBJECT,
                "ObjectCtor.defineProperties": OBJECT, "ObjectCtor.getOwnPropertyDescriptors": OBJECT,
                "ObjectCtor.getOwnPropertySymbols": ARRAY, "ObjectCtor.hasOwn": BOOLEAN,
                "Reflect.isExtensible": BOOLEAN, "Reflect.preventExtensions": BOOLEAN,
                "Number.toLocaleString": STRING, "Number.toSource": STRING, "BigInt.toLocaleString": STRING,
                "RegExp.toSource": STRING, "RegExp.compile": REGEXP, "ArrayBufferCtor.isView": BOOLEAN,
                "ArrayBuffer.resize": UNDEFINED, "ArrayBuffer.transfer": ARRAY_BUFFER,
                "ArrayBuffer.transferToFixedLength": ARRAY_BUFFER,
                "PromiseCtor.resolve": PROMISE, "PromiseCtor.reject": PROMISE, "PromiseCtor.all": PROMISE,
                "PromiseCtor.allSettled": PROMISE, "PromiseCtor.any": PROMISE, "PromiseCtor.race": PROMISE,
                "PromiseCtor.try": PROMISE, "PromiseCtor.withResolvers": OBJECT,
                "Object.toLocaleString": STRING, "Object.toSource": STRING})
# Keys of the overlay only some targets have (the test of the overlay against the table skips them there).
TARGET_DEPENDENT: frozenset[str] = frozenset(
    {f"DataView.{a}{t}" for a in ("get", "set") for t in _DATA_VIEW_BIGINTS + ("Float16",)}
    | {"Date.toGMTString", "ArrayBuffer.resize", "ArrayBuffer.transfer", "ArrayBuffer.transferToFixedLength",
       "PromiseCtor.try", "PromiseCtor.withResolvers", "MapCtor.groupBy", "ObjectCtor.groupBy", "String.toWellFormed",
       "String.isWellFormed", "Array.toReversed", "Array.toSorted", "Array.toSpliced", "Array.with", "Array.findLast",
       "Array.findLastIndex", "TypedArray.toReversed", "TypedArray.toSorted", "TypedArray.with", "TypedArray.findLast",
       "TypedArray.findLastIndex", "ObjectCtor.hasOwn", "ObjectCtor.getOwnPropertyDescriptors", "String.equals",
       "String.equalsIgnoreCase", "String.toSource", "Array.toSource", "Number.toSource", "RegExp.toSource",
       "Object.toSource", "Date.toSource", "RegExp.compile", "Date.getYear", "Date.setYear", "String.trimLeft",
       "String.trimRight", "String.fontcolor", "String.fontsize", "String.italics"}
    | {f"Set.{m}" for m in _SET_ALGEBRA + _SET_TESTS})
# A parameter list, or a list of them for a method called in several ways (`s.replace(regexp, string)`,
# `s.replace(string, function)`). A probed method that takes nothing needs no entry: its arity says so.
PARAMS: dict[str, tuple[Type, ...] | list[tuple[Type, ...]]] = {
    "Array.push": (ANY,), "Array.map": (FUNCTION,), "Array.filter": (FUNCTION,), "Array.forEach": (FUNCTION,),
    "Array.reduce": (FUNCTION, ANY), "Array.join": (STRING,), "Array.indexOf": (ANY,), "Array.slice": (NUMBER, NUMBER),
    "Array.some": (FUNCTION,), "Array.every": (FUNCTION,), "Array.find": (FUNCTION,), "Array.sort": (FUNCTION,),
    "String.charAt": (NUMBER,), "String.charCodeAt": (NUMBER,), "String.codePointAt": (NUMBER,), "String.slice": (NUMBER, NUMBER),
    "String.indexOf": (STRING,), "String.repeat": (NUMBER,), "String.split": (STRING,), "String.padStart": (NUMBER, STRING),
    "Number.toString": (NUMBER,), "Number.toFixed": (NUMBER,), "Number.toPrecision": (NUMBER,),
    "Map.get": (ANY,), "Map.set": (ANY, ANY), "Map.has": (ANY,), "Set.add": (ANY,), "Set.has": (ANY,),
    "Function.call": (ANY,), "Function.apply": (ANY, ARRAY), "Function.bind": (ANY,),
    "ObjectCtor.keys": (OBJECT,), "ObjectCtor.values": (OBJECT,), "ObjectCtor.entries": (OBJECT,), "ObjectCtor.freeze": (OBJECT,),
    "ObjectCtor.seal": (OBJECT,), "ObjectCtor.preventExtensions": (OBJECT,), "ObjectCtor.getPrototypeOf": (OBJECT,),
    "ObjectCtor.setPrototypeOf": (OBJECT, ANY), "ObjectCtor.is": (ANY, ANY), "ObjectCtor.assign": (OBJECT, ANY),
    "ObjectCtor.getOwnPropertyNames": (OBJECT,), "ObjectCtor.defineProperty": (OBJECT, ANY, OBJECT),
    "JSON.stringify": (ANY,), "JSON.parse": (STRING,),
    "Reflect.get": (OBJECT, ANY), "Reflect.set": (OBJECT, ANY, ANY), "Reflect.has": (OBJECT, ANY), "Reflect.ownKeys": (OBJECT,),
    "Reflect.apply": (FUNCTION, ANY, ARRAY), "Reflect.construct": (FUNCTION, ARRAY),
    "Math.imul": (NUMBER, NUMBER), "Math.max": (NUMBER, NUMBER), "Math.min": (NUMBER, NUMBER), "Math.pow": (NUMBER, NUMBER),
    "Math.floor": (NUMBER,), "Math.abs": (NUMBER,), "Math.sqrt": (NUMBER,), "Math.round": (NUMBER,), "Math.trunc": (NUMBER,),
    "StringCtor.fromCharCode": (NUMBER,), "NumberCtor.isInteger": (ANY,), "SymbolCtor.for": (STRING,),
    "BigIntCtor.asIntN": (NUMBER, BIGINT), "BigIntCtor.asUintN": (NUMBER, BIGINT),
}
_REPLACE = [(REGEXP, STRING), (REGEXP, FUNCTION), (STRING, STRING), (STRING, FUNCTION)]
_SPLICE = [(NUMBER,), (NUMBER, NUMBER), (NUMBER, NUMBER, ANY), (NUMBER, NUMBER, ANY, ANY)]
_REDUCE = [(FUNCTION,), (FUNCTION, ANY)]
PARAMS.update({
    # strings: the methods that take a regular expression first
    "String.match": [(REGEXP,), (STRING,)], "String.matchAll": [(REGEXP,)], "String.search": [(REGEXP,), (STRING,)],
    "String.replace": _REPLACE, "String.replaceAll": _REPLACE,
    "String.split": [(STRING,), (REGEXP,), (STRING, NUMBER), (REGEXP, NUMBER)],
    "String.padEnd": [(NUMBER,), (NUMBER, STRING)], "String.padStart": [(NUMBER,), (NUMBER, STRING)],
    "String.at": (NUMBER,), "String.substr": [(NUMBER,), (NUMBER, NUMBER)],
    "String.substring": [(NUMBER,), (NUMBER, NUMBER)], "String.slice": [(NUMBER,), (NUMBER, NUMBER)],
    "String.normalize": [(), (STRING,)], "String.localeCompare": (STRING,), "String.concat": [(STRING,), (ANY, ANY)],
    "String.endsWith": [(STRING,), (STRING, NUMBER)], "String.startsWith": [(STRING,), (STRING, NUMBER)],
    "String.includes": [(STRING,), (STRING, NUMBER)], "String.indexOf": [(STRING,), (STRING, NUMBER)],
    "String.lastIndexOf": [(STRING,), (STRING, NUMBER)], "String.equals": (STRING,), "String.equalsIgnoreCase": (STRING,),
    "String.anchor": (STRING,), "String.link": (STRING,), "String.fontcolor": (STRING,), "String.fontsize": (NUMBER,),
    "RegExp.exec": (STRING,), "RegExp.test": (STRING,), "RegExp.compile": [(STRING,), (STRING, STRING)],
    # dates
    "Date.setDate": (NUMBER,), "Date.setUTCDate": (NUMBER,), "Date.setMilliseconds": (NUMBER,),
    "Date.setUTCMilliseconds": (NUMBER,), "Date.setTime": (NUMBER,), "Date.setYear": (NUMBER,),
    "Date.setFullYear": [(NUMBER,), (NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER)],
    "Date.setUTCFullYear": [(NUMBER,), (NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER)],
    "Date.setHours": [(NUMBER,), (NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER, NUMBER)],
    "Date.setUTCHours": [(NUMBER,), (NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER, NUMBER)],
    "Date.setMinutes": [(NUMBER,), (NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER)],
    "Date.setUTCMinutes": [(NUMBER,), (NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER)],
    "Date.setMonth": [(NUMBER,), (NUMBER, NUMBER)], "Date.setUTCMonth": [(NUMBER,), (NUMBER, NUMBER)],
    "Date.setSeconds": [(NUMBER,), (NUMBER, NUMBER)], "Date.setUTCSeconds": [(NUMBER,), (NUMBER, NUMBER)],
    "Date.toJSON": [(), (STRING,)],
    "DateCtor.UTC": [(NUMBER,), (NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER), (NUMBER,) * 5, (NUMBER,) * 7],
    "DateCtor.parse": (STRING,),
    # typed arrays and buffers
    "TypedArray.at": (NUMBER,), "TypedArray.copyWithin": [(NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER)],
    "TypedArray.fill": [(NUMBER,), (NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER)],
    "TypedArray.includes": [(NUMBER,), (NUMBER, NUMBER)], "TypedArray.indexOf": [(NUMBER,), (NUMBER, NUMBER)],
    "TypedArray.lastIndexOf": [(NUMBER,), (NUMBER, NUMBER)], "TypedArray.join": [(), (STRING,)],
    "TypedArray.reduce": _REDUCE, "TypedArray.reduceRight": _REDUCE,
    "TypedArray.set": [(ARRAY,), (ARRAY, NUMBER), (TYPED_ARRAY,), (TYPED_ARRAY, NUMBER)],
    "TypedArray.slice": [(), (NUMBER,), (NUMBER, NUMBER)], "TypedArray.subarray": [(), (NUMBER,), (NUMBER, NUMBER)],
    "TypedArray.sort": [(), (FUNCTION,)], "TypedArray.toSorted": [(), (FUNCTION,)], "TypedArray.with": (NUMBER, NUMBER),
    "ArrayBuffer.slice": [(NUMBER,), (NUMBER, NUMBER)], "ArrayBuffer.resize": (NUMBER,), "ArrayBufferCtor.isView": (ANY,),
    # arrays: what the first overlay left out
    "Array.concat": [(ARRAY,), (ANY,), (ARRAY, ANY)], "Array.copyWithin": [(NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER)],
    "Array.fill": [(ANY,), (ANY, NUMBER), (ANY, NUMBER, NUMBER)], "Array.flat": [(), (NUMBER,)],
    "Array.includes": [(ANY,), (ANY, NUMBER)], "Array.indexOf": [(ANY,), (ANY, NUMBER)],
    "Array.lastIndexOf": [(ANY,), (ANY, NUMBER)], "Array.reduce": _REDUCE, "Array.reduceRight": _REDUCE,
    "Array.splice": _SPLICE, "Array.toSpliced": _SPLICE, "Array.unshift": [(ANY,), (ANY, ANY)],
    "Array.push": [(ANY,), (ANY, ANY)], "Array.with": (NUMBER, ANY), "Array.at": (NUMBER,),
    "Array.sort": [(), (FUNCTION,)], "Array.toSorted": [(), (FUNCTION,)], "Array.join": [(), (STRING,)],
    "Array.slice": [(), (NUMBER,), (NUMBER, NUMBER)],
    "ArrayCtor.from": [(ARRAY,), (ARRAY, FUNCTION), (STRING,), (OBJECT,), (SET,), (MAP,)],
    "ArrayCtor.of": [(ANY,), (ANY, ANY, ANY)], "ArrayCtor.isArray": (ANY,),
    # collections
    "Map.delete": (ANY,), "Map.forEach": (FUNCTION,), "Set.delete": (ANY,), "Set.forEach": (FUNCTION,),
    "WeakMap.get": (OBJECT,), "WeakMap.set": (OBJECT, ANY), "WeakMap.has": (OBJECT,), "WeakMap.delete": (OBJECT,),
    "WeakSet.add": (OBJECT,), "WeakSet.has": (OBJECT,), "WeakSet.delete": (OBJECT,),
    "MapCtor.groupBy": (ARRAY, FUNCTION), "ObjectCtor.groupBy": (ARRAY, FUNCTION),
    # promises
    "Promise.then": [(FUNCTION,), (FUNCTION, FUNCTION)], "Promise.catch": (FUNCTION,), "Promise.finally": (FUNCTION,),
    "PromiseCtor.resolve": (ANY,), "PromiseCtor.reject": (ANY,), "PromiseCtor.all": (ARRAY,),
    "PromiseCtor.allSettled": (ARRAY,), "PromiseCtor.any": (ARRAY,), "PromiseCtor.race": (ARRAY,),
    "PromiseCtor.try": [(FUNCTION,), (FUNCTION, ANY)],
    # objects and reflection
    "Object.hasOwnProperty": (STRING,), "Object.isPrototypeOf": (OBJECT,), "Object.propertyIsEnumerable": (STRING,),
    "Object.__defineGetter__": (STRING, FUNCTION), "Object.__defineSetter__": (STRING, FUNCTION),
    "Object.__lookupGetter__": (STRING,), "Object.__lookupSetter__": (STRING,),
    "ObjectCtor.create": [(OBJECT,), (NULL,), (OBJECT, OBJECT)], "ObjectCtor.defineProperties": (OBJECT, OBJECT),
    "ObjectCtor.fromEntries": [(ARRAY,), (MAP,)], "ObjectCtor.getOwnPropertyDescriptor": (OBJECT, STRING),
    "ObjectCtor.getOwnPropertyDescriptors": (OBJECT,), "ObjectCtor.getOwnPropertySymbols": (OBJECT,),
    "ObjectCtor.hasOwn": (OBJECT, STRING), "ObjectCtor.isExtensible": (OBJECT,), "ObjectCtor.isFrozen": (OBJECT,),
    "ObjectCtor.isSealed": (OBJECT,), "ObjectCtor.assign": [(OBJECT, ANY), (OBJECT, OBJECT, OBJECT)],
    "Reflect.defineProperty": (OBJECT, STRING, OBJECT), "Reflect.deleteProperty": (OBJECT, STRING),
    "Reflect.getOwnPropertyDescriptor": (OBJECT, STRING), "Reflect.getPrototypeOf": (OBJECT,),
    "Reflect.setPrototypeOf": [(OBJECT, OBJECT), (OBJECT, NULL)], "Reflect.isExtensible": (OBJECT,),
    "Reflect.preventExtensions": (OBJECT,), "Reflect.get": [(OBJECT, ANY), (OBJECT, STRING, ANY)],
    "Reflect.set": [(OBJECT, ANY, ANY), (OBJECT, STRING, ANY, ANY)], "Reflect.construct": [(FUNCTION, ARRAY), (FUNCTION, ARRAY, FUNCTION)],
    "JSON.stringify": [(ANY,), (ANY, FUNCTION), (ANY, ARRAY), (ANY, NULL, NUMBER), (ANY, NULL, STRING)],
    "JSON.parse": [(STRING,), (STRING, FUNCTION)],
    # numbers and the rest
    "Number.toExponential": [(), (NUMBER,)], "Number.toString": [(), (NUMBER,)], "Number.toFixed": [(), (NUMBER,)],
    "Number.toPrecision": [(), (NUMBER,)],
    "NumberCtor.parseFloat": (STRING,), "NumberCtor.parseInt": [(STRING,), (STRING, NUMBER)],
    "NumberCtor.isSafeInteger": (ANY,), "NumberCtor.isNaN": (ANY,), "NumberCtor.isFinite": (ANY,),
    "StringCtor.fromCodePoint": [(NUMBER,), (NUMBER, NUMBER)], "StringCtor.fromCharCode": [(NUMBER,), (NUMBER, NUMBER)],
    "SymbolCtor.keyFor": (SYMBOL,), "Math.atan2": (NUMBER, NUMBER), "Math.hypot": [(NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER)],
    "Math.max": [(NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER), ()], "Math.min": [(NUMBER, NUMBER), (NUMBER, NUMBER, NUMBER), ()],
})
PARAMS.update({f"Array.{m}": [(FUNCTION,), (FUNCTION, ANY)] for m in _ARRAY_CALLBACKS})
PARAMS.update({f"TypedArray.{m}": [(FUNCTION,), (FUNCTION, ANY)] for m in _ARRAY_CALLBACKS if m != "flatMap"})
PARAMS.update({f"Math.{m}": (NUMBER,) for m in _MATH_NUMBER + ("clz32",)
               if f"Math.{m}" not in PARAMS and m != "random"})
PARAMS.update({f"DataView.get{t}": [(NUMBER,), (NUMBER, BOOLEAN)] for t in _DATA_VIEW_NUMBERS + _DATA_VIEW_BIGINTS})
PARAMS.update({f"DataView.set{t}": [(NUMBER, NUMBER), (NUMBER, NUMBER, BOOLEAN)] for t in _DATA_VIEW_NUMBERS})
PARAMS.update({f"DataView.set{t}": [(NUMBER, BIGINT), (NUMBER, BIGINT, BOOLEAN)] for t in _DATA_VIEW_BIGINTS})
PARAMS.update({f"Set.{m}": (SET,) for m in _SET_ALGEBRA + _SET_TESTS})
# The global functions: what `f(...)` takes, for the type of the builtin.
FUNCTION_PARAMS: dict[str, tuple[Type, ...]] = {
    "parseInt": (STRING, NUMBER), "parseFloat": (STRING,), "isNaN": (ANY,), "isFinite": (ANY,),
    "encodeURI": (STRING,), "decodeURI": (STRING,), "encodeURIComponent": (STRING,), "decodeURIComponent": (STRING,),
    "escape": (STRING,), "unescape": (STRING,),
}


def overloads_of(full: str, arity: int) -> tuple[tuple[Type, ...], ...]:
    entry = PARAMS.get(full)
    if entry is None:
        return ((),) if arity == 0 else ()
    return tuple(entry) if isinstance(entry, list) else (entry,)

# The Java boundary (harness-java/.../JavaProbe.java): methods of the `J` host object.
_J_METHODS: tuple[tuple[str, int, tuple[Type, ...], Type], ...] = (
    ("takesInt", 1, (NUMBER,), INTEGER), ("takesLong", 1, (NUMBER,), NUMBER), ("takesShort", 1, (NUMBER,), INTEGER),
    ("takesByte", 1, (NUMBER,), INTEGER), ("takesChar", 1, (STRING,), STRING), ("takesFloat", 1, (NUMBER,), FLOAT),
    ("takesDouble", 1, (NUMBER,), FLOAT), ("takesBoolean", 1, (BOOLEAN,), BOOLEAN), ("takesString", 1, (STRING,), STRING),
    ("takesInteger", 1, (NUMBER,), INTEGER), ("takesNumber", 1, (NUMBER,), NUMBER), ("takesBigInteger", 1, (BIGINT,), BIGINT),
    ("takesCharSequence", 1, (STRING,), STRING),
    ("echo", 1, (ANY,), ANY), ("typeOf", 1, (ANY,), STRING), ("over", 1, (ANY,), STRING),
    ("anInt", 0, (), INTEGER), ("aLong", 0, (), NUMBER), ("maxLong", 0, (), NUMBER), ("aFloat", 0, (), FLOAT),
    ("aDouble", 0, (), FLOAT), ("negZero", 0, (), FLOAT), ("nan", 0, (), FLOAT), ("aShort", 0, (), INTEGER),
    ("aByte", 0, (), INTEGER), ("aChar", 0, (), STRING), ("boxedInt", 0, (), INTEGER), ("boxedLong", 0, (), NUMBER),
    ("bigInteger", 0, (), BIGINT), ("aString", 0, (), STRING), ("nothing", 0, (), NULL),
    ("intArray", 1, (NUMBER,), Type.object("JavaArray")), ("doubleArray", 1, (NUMBER,), Type.object("JavaArray")),
    ("objectArray", 1, (NUMBER,), Type.object("JavaArray")), ("stringArray", 0, (), Type.object("JavaArray")),
    ("list", 0, (), Type.object("JavaList")), ("map", 0, (), Type.object("JavaMap")),
    ("sum", 1, (ANY,), NUMBER), ("size", 1, (OBJECT,), INTEGER), ("get", 2, (OBJECT, ANY), ANY),
    ("bump", 0, (), INTEGER),
)
_J_PROPERTIES: tuple[tuple[str, Type], ...] = (("field", INTEGER), ("PI_ISH", FLOAT), ("staticCounter", INTEGER))
# Function.prototype: the probe excludes `Function` from the API generators, but calls, apply and
# bind are language-level operations the generators need.
_FUNCTION_METHODS: tuple[tuple[str, int, tuple[Type, ...], Type], ...] = (
    ("call", 1, (ANY,), ANY), ("apply", 2, (ANY, ARRAY), ANY), ("bind", 1, (ANY,), FUNCTION), ("toString", 0, (), STRING),
)
HAND_WRITTEN_RECEIVERS: frozenset[str] = frozenset({"J", "Function"})

# Host hooks and globals the probe excludes from the API generators but the IL needs by name.
_HOST_BUILTINS: tuple[Builtin, ...] = (
    Builtin("J", Type.object("J", props=frozenset(Key(n) for n, _ in _J_PROPERTIES)), group="J"),
    Builtin("__pause", FUNCTION, calls=ANY, signature=Signature((Param(ANY),), ANY)),
    Builtin("Continuation", Type.function(group="Continuation" + _CTOR), constructs=INSTANCE_TYPE["Continuation"], group="Continuation"),
    Builtin("eval", FUNCTION, calls=ANY, signature=Signature((Param(STRING),), ANY)),
    Builtin("Function", FUNCTION, constructs=FUNCTION, calls=FUNCTION, group="Function"),
    Builtin("globalThis", OBJECT, group="GlobalThis"),
)
_EXCLUDED_FROM_API = probe.EXCLUDED_GLOBALS


# ------------------------------------------------------------------------------- building
def _load_table(path: Path = RHINO_TABLE_PATH) -> dict[str, Any]:
    table = probe.load(path)
    if table is None:
        raise RuntimeError(f"capability table missing: {path}; run `oxpecker probe --target {path.stem}`")
    from ..crossver import baseline
    if path == RHINO_TABLE_PATH and baseline():      # comparing two Rhinos: what both have
        other = probe.load(targets.capabilities(baseline()))
        if other is None:
            raise RuntimeError(f"capability table missing for baseline {baseline()}; run `oxpecker probe --target {baseline()}`")
        table = probe.intersect(table, other)
    return table


def _builtin_from_table(name: str, info: dict[str, Any], globals_: dict[str, str]) -> Builtin | None:
    if not _is_identifier(name):
        return None
    if name in GLOBAL_TYPES:
        t = GLOBAL_TYPES[name]
        return Builtin(name, t, group=t.group)
    kind = globals_.get(name)
    if info.get("isCtor"):
        group = INSTANCE_GROUP.get(name, name)
        return Builtin(name, Type.function(group=name + _CTOR),
                       constructs=None if name in NOT_CONSTRUCTIBLE else Type.object(group),
                       calls=CALLS.get(name), group=group)
    if kind == "function":
        params = FUNCTION_PARAMS.get(name)
        sig = None if params is None else Signature(
            tuple(Param(t, ParamMode.PLAIN if i == 0 else ParamMode.OPT) for i, t in enumerate(params)), CALLS.get(name, ANY))
        return Builtin(name, Type.function(sig, group=name + _CTOR), calls=CALLS.get(name, ANY), signature=sig)
    return Builtin(name, Type.object(name), group=name)


def _parse_member(entry: str) -> tuple[str, str, int] | None:
    """'push/1' -> ('method', 'push', 1); 'size:acc' -> ('accessor', 'size', 0); 'x=' -> ('data', 'x', 0)."""
    if entry.startswith("Symbol("):
        return None
    if "/" in entry:
        name, _, arity = entry.rpartition("/")
        return ("method", name, int(arity))
    if entry.endswith(":acc"):
        return ("accessor", entry[:-4], 0)
    if entry.endswith("="):
        return ("data", entry[:-1], 0)
    return None


class _Namespace:
    """Attribute access by registry name plus iteration over all entries."""

    def __init__(self, entries: Mapping[str, Any]):
        self._entries = dict(entries)
        for k, v in entries.items():
            setattr(self, k, v)

    def __iter__(self):
        return iter(self._entries.values())

    def __len__(self) -> int:
        return len(self._entries)

    def __getitem__(self, key: str) -> Any:
        return self._entries[key]

    def get(self, key: str) -> Any:
        return self._entries.get(key)

    def names(self) -> tuple[str, ...]:
        return tuple(self._entries)


def _build(table: dict[str, Any]) -> tuple[_Namespace, _Namespace, _Namespace, dict[str, tuple[Method, ...]], dict[str, frozenset[Key]]]:
    globals_: dict[str, str] = table["globals"]
    ctors: dict[str, dict[str, Any]] = table["constructors"]
    builtins: dict[str, Builtin] = {}
    for name, kind in globals_.items():
        if name in _EXCLUDED_FROM_API or not _is_identifier(name):
            continue
        b = _builtin_from_table(name, ctors.get(name, {}), globals_)
        if b is not None:
            builtins[attr_name(name)] = b
    for b in _HOST_BUILTINS:
        builtins[attr_name(b.name)] = b

    methods: dict[str, Method] = {}
    by_group: dict[str, list[Method]] = {}
    props_by_group: dict[str, set[Key]] = {}
    keys: dict[str, Key] = {}

    def add_method(receiver: str, name: str, arity: int) -> None:
        full = f"{receiver}.{name}"
        overloads = overloads_of(full, arity)
        m = Method(receiver, name, arity, overloads[0] if overloads else (), RETURNS.get(full, ANY), overloads)
        methods[f"{attr_name(receiver)}_{attr_name(name)}"] = m
        by_group.setdefault(receiver, []).append(m)

    for group, members in table.get("protos", {}).items():
        if group in _EXCLUDED_FROM_API or not _is_identifier(group):
            continue
        for entry in members:
            parsed = _parse_member(entry)
            if parsed is None:
                continue
            what, name, arity = parsed
            if not _is_identifier(name):
                continue
            if what == "method":
                add_method(group, name, arity)
            else:
                props_by_group.setdefault(group, set()).add(_key(name))
            keys.setdefault(name, _key(name))
    for owner, members in table.get("statics", {}).items():
        if owner in _EXCLUDED_FROM_API or not _is_identifier(owner):
            continue
        receiver = owner if owner in GLOBAL_TYPES else owner + _CTOR
        for entry in members:
            parsed = _parse_member(entry)
            if parsed is None:
                continue
            what, name, arity = parsed
            if not _is_identifier(name):
                continue
            if what == "method":
                add_method(receiver, name, arity)
            else:
                props_by_group.setdefault(receiver, set()).add(_key(name))
            keys.setdefault(name, _key(name))
    for name, arity, params, returns in _J_METHODS:
        m = Method("J", name, arity, params, returns, (params,))
        methods[f"J_{attr_name(name)}"] = m
        by_group.setdefault("J", []).append(m)
    for name, arity, params, returns in _FUNCTION_METHODS:
        m = Method("Function", name, arity, params, returns, (params,))
        methods[f"FUNCTION_{attr_name(name)}"] = m
        by_group.setdefault("Function", []).append(m)
        keys.setdefault(name, _key(name))
    for name, _ in _J_PROPERTIES:
        props_by_group.setdefault("J", set()).add(_key(name))
    for k in _INTERESTING_KEY_NAMES:
        keys.setdefault(k.name, k)
    for name in _RESULT_KEY_NAMES:
        keys.setdefault(name, _key(name))
    key_ns = {_key_attr(k): k for k in keys.values()}
    return (_Namespace(builtins), _Namespace(key_ns), _Namespace(methods),
            {g: tuple(ms) for g, ms in by_group.items()}, {g: frozenset(ps) for g, ps in props_by_group.items()})


def _key(name: str) -> Key:
    if name == "length":
        return Key(name, KeyKind.LENGTH)
    if name == "__proto__":
        return Key(name, KeyKind.PROTO)
    if name.isdigit():
        return Key(name, KeyKind.INDEX)
    if name in _WELL_KNOWN_NAMES:
        return Key(name, KeyKind.WELL_KNOWN)
    return Key(name, KeyKind.ORDINARY)


def _key_attr(k: Key) -> str:
    if k.kind is KeyKind.INDEX:
        return f"INDEX_{k.name}"
    if k.name == "!":
        return "BANG"
    return attr_name(k.name) if _is_identifier(k.name) else "KEY_" + re.sub(r"\W", "_", k.name).upper()


_WELL_KNOWN_NAMES = frozenset({"constructor", "toString", "valueOf", "prototype", "name", "message", "hasOwnProperty",
                               "toJSON", "then", "next", "done", "value", "get", "set", "has"})
_INTERESTING_KEY_NAMES: tuple[Key, ...] = tuple(
    [Key(n) for n in ("a", "b", "c", "d", "e", "f", "x", "y", "m", "n", "g", "foo", "!")]
    + [Key(n, KeyKind.INDEX) for n in ("0", "1", "2", "10", "42")]
    + [Key("length", KeyKind.LENGTH), Key("__proto__", KeyKind.PROTO)]
    + [Key(n, KeyKind.WELL_KNOWN) for n in sorted(_WELL_KNOWN_NAMES)]
)

# Keys of what builtins answer with (a match array, a settled-promise record, an iterator step):
# readable by name, not part of the pool the property generators draw from.
_RESULT_KEY_NAMES: tuple[str, ...] = ("index", "input", "groups", "lastIndex", "source", "flags", "global", "sticky",
                                      "unicode", "ignoreCase", "multiline", "dotAll", "status", "reason", "errors",
                                      "byteLength", "byteOffset", "buffer", "size", "description", "g1", "g2",
                                      "promise", "resolve", "reject", "proxy", "revoke", "revocable", "match", "matchAll", "replace", "search", "split",
                                      "raw", "cause", "stack", "enumerable", "configurable", "writable")
_TABLE = _load_table()
Builtins, Keys, Methods, METHODS_BY_GROUP, PROPS_BY_GROUP = _build(_TABLE)
PROBED_RHINO: str = str(_TABLE.get("rhino", ""))
SYNTAX_KEYS: frozenset[str] = frozenset(_TABLE.get("syntax", {}))
CATCH_PATTERN, CATCH_UNBOUND = "catch-destructure", "optional-catch"   # syntax keys named where a generator file may not spell a keyword
WITHOUT_SYNTAX_ENV = "OXPECKER_WITHOUT_SYNTAX"       # comma-separated syntax keys to draw without (`--without-syntax`)


def without_syntax() -> frozenset[str]:
    """The syntax keys the process was asked to do without: the forms are drawn as if the target
    did not parse them, which is how a form's share of completion, coverage or findings is
    measured on the same seeds. An unknown key is an error, not a silent no-op."""
    asked = frozenset(k.strip() for k in os.environ.get(WITHOUT_SYNTAX_ENV, "").split(",") if k.strip())
    unknown = sorted(asked - SYNTAX_KEYS)
    if unknown:
        raise ValueError(f"{WITHOUT_SYNTAX_ENV}: no syntax key {', '.join(unknown)} in the capability table "
                         f"(keys: {', '.join(sorted(SYNTAX_KEYS))})")
    return asked


SYNTAX_SUPPORTED: frozenset[str] = frozenset(k for k, v in _TABLE.get("syntax", {}).items() if v.get("supported")) - without_syntax()


def _regexp_features():
    from .regexp import Features
    return Features(named_groups="regexp-named-groups" in SYNTAX_SUPPORTED, lookbehind="regexp-lookbehind" in SYNTAX_SUPPORTED,
                    unicode="regexp-unicode" in SYNTAX_SUPPORTED,
                    properties="regexp-unicode-property" in SYNTAX_SUPPORTED,
                    unicode_ignore_case="regexp-unicode-ignorecase" in SYNTAX_SUPPORTED)


REGEXP_FEATURES = _regexp_features()
# Whether RegExp.prototype has the methods strings delegate to (`re[Symbol.replace](s, r)`).
REGEXP_SYMBOL_METHODS: bool = "Symbol(Symbol.replace)" in _TABLE.get("protos", {}).get("RegExp", ())


def methods_of(group: str | None) -> tuple[Method, ...]:
    return METHODS_BY_GROUP.get(group or "", ())


_PRIMITIVE_GROUPS: tuple[tuple[Type, str], ...] = (
    (STRING, "String"), (NUMBER, "Number"), (BIGINT, "BigInt"), (BOOLEAN, "Boolean"), (SYMBOL, "Symbol"))


def receiver_group(t: Type) -> str | None:
    """The group whose methods a value of type `t` answers to: an object's own group, or the
    wrapper's for a value known to be a string, a number, a bigint, a boolean or a symbol."""
    if t.group:
        return t.group
    if t.is_nothing:
        return None
    for prim, group in _PRIMITIVE_GROUPS:
        if t.Is(prim):
            return group
    if t.Is(FUNCTION):
        return "Function"
    return None


def props_of(group: str | None) -> frozenset[Key]:
    return PROPS_BY_GROUP.get(group or "", frozenset())


def builtin_named(name: str) -> Builtin:
    b = Builtins.get(attr_name(name))
    if b is None:
        raise KeyError(name)
    return b


# ------------------------------------------------------------------------------- pools (simplest first)
INTERESTING_INTEGERS: tuple[int, ...] = (
    0, 1, 2, 3, 4, 5, 7, 8, 10, 16, 64, 127, 128, 255, 256, 1000, 1024, 4096, 65535, 65536,
    2 ** 30, 2 ** 31 - 1, 2 ** 31, 2 ** 32 - 1, 2 ** 32, 2 ** 53 - 1, 2 ** 53,
    0x3FFFFFFF, 0x40000000, 0x7FFFFFFE, 0xBFFFFFFF, 0xC0000000, 0xFFFFFFFE,
)
INTERESTING_FLOATS: tuple[float, ...] = (
    0.0, 0.5, 1.0, 1.5, 0.1, 2.0, 3.0, 1e3, 1e6, 1e9, 1e12, 1e21, 1e-15, 5e-324, 2.2250738585072014e-308,
    1.7976931348623157e308, 4503599627370496.0, 9007199254740992.0,
)
INTERESTING_STRINGS: tuple[str, ...] = ("", "a", "0", "1", "-0", "10", "abc", "1e3", " 1", "x", "length", "undefined",
                                        "NaN", "true", "é", "😀", "\ud800", "\n", "\\", "\"", "'")
# Text the builtin generators hand to parsers and formatters (il/generators/builtins.py): strings in the
# shapes each parser branches on, valid and not. Data for string literals, never code.
DATE_TEXTS = ("2024-02-29", "2024-02-29T12:34:56Z", "2024-02-29T12:34:56.789+05:30", "2023-02-29", "1970-01-01T00:00:00.000Z",
              "+275760-09-13T00:00:00.000Z", "-000001-01-01T00:00:00Z", "2024-13-01", "2024-01-01T24:00:00Z", "2024",
              "2024-06", "Thu, 01 Jan 1970 00:00:00 GMT", "Feb 29 2024 10:00:00 GMT+0100", "1/2/2003", "12/31/1999 23:59:59",
              "Jan 1 2000", "1 January 2000 12:00 UTC", "Tue Mar 05 2024 10:20:30 GMT-0800 (PST)", "2024-02-29 12:34",
              "2024-02-29T12:34", "T12:00", "", "yesterday", "0", "99", "2024-02-29T12:34:56.1234567Z", "24 Feb 29",
              "Sat, 30 Feb 2024 00:00:00 GMT", "12:30 PM 1/1/2000", "Mon Jan 01 2000 00:00:00 GMT+0000 (UTC)")
JSON_TEXTS = ('{"a":1,"b":[1,2,{"c":null}]}', '[1,"2",true,null,-0,1e3,0.5]', '"\\ud800\\n\\u0041"', "1e400", '{"__proto__":1,"a":{"b":{"c":[]}}}',
              " [ ] ", '{"a":1,"a":2}', "null", "-0", '[[[[[]]]]]', '{"0":0,"length":1}', '"x"', "{", "[1,]", "{'a':1}", "01", "",
              '{"a":1}x', '"\\x41"', "[1 2]", '{"a"}', "NaN", "\t\n 1 ", '{"k":"\\"\\\\\\/\\b\\f\\r\\t"}')
ENCODED_TEXTS = ("a b", "%41%62", "%E4%B8%AD", "%F0%9F%98%80", "ü/?:@&=+$,#", ";/?:@&=+$,#-_.!~*'()", "%2F%3f%23", "%u0041%u00e9",
                 "😀é中", "%", "%4", "%zz", "%C3", "%E4%B8", "%FF", "\ud800", "a%20b%2", "%25", "+", "%ED%A0%80")
NUMBER_TEXTS = ("0x1F", " 12px", "1e3", "-0", "Infinity", "-Infinity", ".5", "5.", "0b101", "0o17", "1_000", "0.0000001",
                "123456789012345678901234567890", "+.e1", "1e-7", "  \n42  ", "0x", "1e", "९", "1,5", "0X1f", "-0x10", "1e400",
                "4.9e-324", "9007199254740993", "", " ", "infinity", "+1", "1.7976931348623159e308", "0.1e-1", "Zz")
# Pattern text for `new RegExp(text)` that the pattern tree (il/regexp.py) does not draw: the legacy grammar's
# octal escapes and backreferences past the last group, control and hex escapes, `\k` with and without a named
# group, braces that are not a quantifier. Valid or not depends on the `u` flag. Data for string literals.
LEGACY_REGEXP_TEXTS = ('\\1(a)', '(a)\\2', '\\8', '\\101', '\\0', '\\00', '\\012', '\\377', '\\400', '[\\1]', '[\\b]', '\\c', '\\cA', '\\c1', '[\\cA-\\cZ]', '\\k<a>', '(?<a>.)\\k<a>', '(?<a>x)|(?<b>y)', '\\x41', '\\x4', '\\u0041', '\\u{1F600}', '\\u{41}', '(?<=\\1(a))b', '(?<!a)b+', '[\\d-x]', '[\\w\\s]+', '\\p{L}+', '\\P{Lu}', 'a{,2}', 'a{2', 'x*?y+?', '(?:a|b){2,3}?', '\\/', '[^]', '[]', '\\-', '(a)|\\1b')
# Text for template literals, which the lifter spells with the escapes of the template grammar
# (lift.spell_template_part): control characters, a dollar that opens nothing, astral and Latin-1 characters.
TEMPLATE_TEXTS = ('a\tb', '\x00', '\x01\x1f', '\u2028', '$', '$$', '{', 'a$b', '\r\n', '\x0b\x0c\x08', '\U0001f600', '\xe9', 'x\x001', '\'"', 'l1\nl2', '}')
NORMAL_FORMS = ("NFC", "NFD", "NFKC", "NFKD", "nfc", "")
TEXTS = ("abc", "Hello, World", "  padded \t", "é́ﬃÅ", "😀a😀", "\ud83d", "a\ud800b", "İstanbul ǅ ß", "aXbXc", "x", "",
         "0123456789", "line1\nline2", "тест", "a-b_c d")
GENERATOR_STEPS: tuple[str, ...] = ("next", "next", "next", "return", "throw")   # method names of a generator object
JS_TYPE_NAMES: tuple[str, ...] = ("undefined", "boolean", "number", "string", "symbol", "function", "object", "bigint")
INTERESTING_KEYS: tuple[Key, ...] = _INTERESTING_KEY_NAMES
ORDINARY_KEYS: tuple[Key, ...] = tuple(k for k in INTERESTING_KEYS if k.kind is KeyKind.ORDINARY)
INDEX_KEYS: tuple[Key, ...] = tuple(k for k in INTERESTING_KEYS if k.kind is KeyKind.INDEX)

# From Fuzzilli's interestingRegExps (JavaScriptEnvironment.swift:76-303), the part Rhino's engine parses;
# (pattern, flags the pattern is incompatible with). Characters are pattern text, not code.
from .ops import RegExpFlag as _RF  # noqa: E402

REGEXP_PATTERNS: tuple[tuple[str, _RF], ...] = (
    ("a", _RF.NONE), ("ab", _RF.NONE), ("a|b", _RF.NONE), ("a*", _RF.NONE), ("a+", _RF.NONE), ("a?", _RF.NONE),
    ("a{2}", _RF.NONE), ("a{1,3}", _RF.NONE), ("[abc]", _RF.NONE), ("[^abc]", _RF.NONE), ("[a-z]", _RF.NONE),
    ("\\d+", _RF.NONE), ("\\w*", _RF.NONE), ("\\s", _RF.NONE), (".", _RF.NONE), ("^a", _RF.NONE), ("a$", _RF.NONE),
    ("(a)(b)?", _RF.NONE), ("(?:ab)+", _RF.NONE), ("(a)\\1", _RF.NONE), ("(?<n>a)", _RF.NONE), ("(?=a)", _RF.NONE),
    ("(?!a)", _RF.NONE), ("(?<=a)b", _RF.NONE), ("(?<!a)b", _RF.NONE), ("\\b", _RF.NONE), ("a*?", _RF.NONE),
    ("[\\u0041-\\u005A]", _RF.NONE), ("\\u{1F600}", _RF.IGNORE_CASE),
)
REGEXP_QUANTIFIERS: tuple[str, ...] = ("*", "+", "?")

TYPED_ARRAY_CONSTRUCTORS: tuple[Builtin, ...] = tuple(Builtins[attr_name(n)] for n in _TYPED_ARRAYS if Builtins.get(attr_name(n)))
ERROR_CONSTRUCTORS: tuple[Builtin, ...] = tuple(Builtins[attr_name(n)] for n in _ERRORS if Builtins.get(attr_name(n)))
BUILTIN_POOL: tuple[Builtin, ...] = tuple(sorted((b for b in Builtins if b.name not in ("J", "__pause", "Continuation")),
                                                 key=lambda b: b.name))


def overlay_keys() -> frozenset[str]:
    """The overlay's method names that this target's table must have (`TARGET_DEPENDENT` ones only if it does)."""
    present = table_method_keys()
    return frozenset(k for k in set(RETURNS) | set(PARAMS) if k.split(".")[0] not in HAND_WRITTEN_RECEIVERS
                     and (k not in TARGET_DEPENDENT or k in present))


def table_method_keys() -> frozenset[str]:
    return frozenset(f"{m.receiver}.{m.name}" for m in Methods if m.receiver not in HAND_WRITTEN_RECEIVERS)
