// Rhino 1.9.2 and master a2b607f3c5, every mode: this regular expression literal crashes the
// regexp compiler with java.lang.NullPointerException ('Cannot read field "op" because "n.kid"
// is null'), which the script cannot catch. engine262 compiles it (oxpecker judge: all-wrong).
//   interpreted: crash (NullPointerException)     compiled: crash (NullPointerException)
// The pattern is as the shrinker left it, and the shrinker does not shrink inside a pattern, so
// what it depends on is not known: an alternation whose second branch is a negative lookahead
// that itself holds an alternation with an empty group, under the `u` flag, between an empty
// group and a lone surrogate. Eleven simpler patterns with the same parts (a lookahead holding
// an alternation, an empty group in an alternation, an empty group before a property escape in
// a lookahead) all compile.
// Found by `oxpecker fuzz` on 1.9.2 (hour-long campaign census-long-2026-12-29-192, 2026-12-29), drawn by the regexp
// generator, shrunk by `oxpecker shrink` from three lines to one.
// Replay: oxpecker diff tests/regressions/regexp-lookahead-alternation-unicode-npe-both-modes.js
var o55 = /(?:)(?:\p{N}|(?!$.[^\S]|b.\uD800[^\s\W]|(?:)\P{Lu}))\uD800$/gu;
