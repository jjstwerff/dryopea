<!--
Copyright (c) 2026 Jurjen Stellingwerff
SPDX-License-Identifier: LGPL-3.0-or-later
-->

# Loft language notes & gotchas in dryopea

Referenced from `CLAUDE.md`.  All 13+ compiler defects that previously lived
on this page (`loft#852`, `loft#866`, `loft#873`, `loft#876`, `loft#877`,
`loft#880`, `loft#883`, `loft#894`, `loft#914`, `loft#915`, `loft#918`,
`loft#935`, `loft#955`, `loft#962`, `loft#974`) are **closed upstream as of
loft 2026-12**, and dryopea's forced `--interpret` workarounds and inline
hash/field-copy workarounds have been retired.

What remains below are genuine language semantics and test-runner rules to
keep in mind when editing dryopea.

## Values, views and `-> &T` place accessors

- **A plain `-> Struct` return is a copy; `-> &Struct` / `-> const &Struct`
  returns a live place.**
  Mutating a value returned from a `-> Struct` function writes a temporary
  and triggers `warning[lost-write]`.  When an accessor is meant to expose a
  live element or avoid copying a large collection-bearing struct, return a
  place rooted in the container parameter:
  - `field_of(fields, kind) -> const &FlowField?` (`src/spawn.loft`) —
    zero-copy read-only view of the class's flow field.
  - `partset_get(ps, name) -> &Part?` (`src/part.loft`) — zero-copy view
    into the part catalogue.
  - `wave_enemy_at`, `wave_crew_at`, `tower_at`, `cargo_at`, `poi_mob_at` —
    mutable place accessors into `WaveState`, `TowerState`, `CargoLayer`,
    and `PoiWorld`.
  - **Negative-index and C-backend note:** `v[-1]` indexes from the end of a
    vector rather than returning `null`, and an early `return null;` before
    `v[i]` in a `-> &T?` accessor loses write-through on `--native`.  Write
    single-exit `v[if i < 0 { len(v) } else { i }]` so negative and
    over-range indices both yield `null` while in-range indices write through
    on both backends.

- **A struct stored into a struct field copies (`advice[avoidable-copy]`);
  a struct parameter or element projection views.**
  `e = state.enemies[i]` or `e = wave_enemy_at(state, i)` views slot `i` in
  place, whereas `w = self.vec_field` copies a vector unless bound with `&`
  (`w = &self.vec_field`).

## Struct literals, JSON casts, and scoping

- **Neutral zero defaults and `*_empty()` factories.**
  Omitting a field with no declared default in a struct literal emits
  `advice[omitted-field-zero]` and fills the type's zero.  Build runtime
  records through their `*_empty()` / `*_new()` factories, and keep neutral
  boolean flags zero-valued (`top_removed`, `spent`, `off`).

- **JSON casts (`text as Struct` / `text as vector<Struct>`).**
  The earlier JSON-cast limits (`@M088` — field-count hangs, ignored field
  defaults, empty-vector native casts) are all fixed on both `--interpret`
  and `--native`.  Unknown JSON fields continue to be ignored leniently,
  which `save.loft` relies on for forward-compatible saves.  `MapFile`'s
  six-field layout and `examples/waves.json`'s schema are now purely design
  choices rather than compiler workarounds.

- **Block-scoped variables and builtin shadowing.**
  Loop variables and block locals end at their closing `}`, and sequential
  loops may reuse short names (`i`, `e`, `h`) at different types.  Local
  bindings may shadow functions (`ticks = 4` vs `ticks()`), so avoid naming
  parameters or locals `ticks` in timing probes where `ticks()` is called.

- **Tuple literals in vectors.**
  An untyped vector-of-tuples literal (`[("drive_north", 119), …]`) does not
  infer a record element type; use a small named `struct` for table rows
  instead (`KeyRow { name, code }`).

## `loft test` collection rule

- **A zero-argument top-level function in `tests/*.loft` is collected as a
  test.**
  `loft test` runs zero-argument `void` functions in test files even if they
  are not named `test_*`, inflating the suite count with a vacuous pass.
  Give test-file helpers at least one parameter, or put shared zero-argument
  factories in `src/`.
