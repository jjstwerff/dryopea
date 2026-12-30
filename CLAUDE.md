<!--
Copyright (c) 2026 Jurjen Stellingwerff
SPDX-License-Identifier: LGPL-3.0-or-later
-->

# Claude Code Instructions for the dryopea Project

## What dryopea is

**dryopea** is a sci-fi free-build / tower-defence game built on
[loft](https://github.com/jjstwerff/loft).  The defining mechanic
is **scramble-and-salvage**: when a base is about to be overrun,
the player fires a rocket out of the core building and evacuates
key components — each carried-out component disables the tower
it came from, so grabbing salvage *hastens* the overrun.
Evacuated components give an advantage at the next base.  A run
is a sequence of bases, chained by what you carry out.

⚠ **It is a strategy game built out of tower-defence mechanisms,
and the player cannot lean back** (project owner, 2026-08-13;
`docs/DESIGN.md` § What kind of game this is).  That is a design
TEST, not flavour, and it is worth knowing before adding a
mechanic: *does this put something in the player's hands at a
moment when using it costs them something?*  A tower's budget
decays per shot and only a player standing at it can refill it;
bodies ramp a kill zone shut until someone drives in and clears
them; salvage decays, so it must be collected at the worst
moment.  A mechanic that hands out a permanent advantage for a
one-time placement decision is what this design avoids — and the
few things that DO let the player rest (an idle tower never
decays, a tower that never fired is never retaliated against)
are load-bearing pressure valves rather than slack.

The full design lives in [`docs/DESIGN.md`](docs/DESIGN.md); the
fiction in [`docs/SETTING.md`](docs/SETTING.md); the feature
roadmap in [`plans/ROADMAP.md`](plans/ROADMAP.md).

## Status

**Active implementation.**  ⚠ **Each plan's own `## Status` is the source of
truth** and [`plans/README.md`](plans/README.md) indexes them.

- **What exists today, one line per shipped phase** —
  [`docs/STATUS.md`](docs/STATUS.md).  Read it to find out whether a thing is
  built before designing around it; ~45 rows from the hex editor through the
  terrain mesh.
- **How the toolchain fails, and how to tell that from a real defect** —
  [`docs/TOOLCHAIN.md`](docs/TOOLCHAIN.md).

⚠⚠ **THE CRITICAL PATH'S FOUR GAPS ARE ALL CLOSED** — building
([`plans/27`](plans/27-building/README.md), 2026-08-27) and the SCRAMBLE
([`plans/28`](plans/28-the-scramble/README.md), 2026-08-28) were the last
two.  ⚠ What follows is `ROADMAP.md` § Then the run becomes a RUN, and
its item **5, helper ORDERS**, shipped the same day
([`plans/29`](plans/29-the-crews-own-work/README.md)): **the crew find
their own work, and you can tell one of them what to do.**  The next
items are **6 the landing flow**, **7 carryover** — the scramble produces
it and nothing consumes it — and **8 the permit clock**, blocked on
`@X287`'s ruling rather than on a mechanism.

**Where the game is right now, plan by plan, with the measurement each one closed on:**
[`docs/STATUS_NARRATIVE.md`](docs/STATUS_NARRATIVE.md).  ⚠ Read the section for a plan before
building on what it shipped; [`docs/STATUS.md`](docs/STATUS.md) is the one-line-per-phase table.

### The three gates, and their numbers

| gate | command | today |
|---|---|---|
| tests | `scripts/test.sh` | **1926 green**, ~320 s on a busy box (592 s beside another suite, 713 s, 753 s, 775 s, 934 s and 1252 s — one of them a `graphics` cdylib rebuild), 166 files |
| scenarios | `scripts/validate.sh` | **79 scripts, 1395 measurements**, ~20 s |
| drawn pixels | `scripts/validate_gl.sh` | **3 fixtures, 55 measurements** (needs xvfb) |
| decision tags | `scripts/tags.sh` — inside `test.sh` | every `@X`/`@M` citation resolves ([`docs/DECISIONS.md`](docs/DECISIONS.md)) |
| formal rules | `scripts/rules.sh` — inside `test.sh` | every `@FR-` citation resolves; coverage only reports ([`docs/FORMAL.md`](docs/FORMAL.md)) |

⚠ `scripts/test.sh` is the canonical runner — **never `loft test` directly**
(§ Key commands says what it does that you would otherwise skip).

⚠⚠ **The tests number in that table READ 1407 UNTIL 2026-08-26 AND THE TREE
MEASURED 1395** (`@M044`) — same tests, twelve fewer collected, because
`loft test` collects zero-argument functions in a test file and the binary on
PATH is dated **2026-08-25** where `@M043` measured on 2026-08-18.  **A suite
total that does not reconcile is a finding** (`@M041`); re-measure the baseline
before quoting a delta, because the number in a doc ages against a binary that
moves ([`docs/TOOLCHAIN.md`](docs/TOOLCHAIN.md) § The BINARY moves under you).

⚠⚠ **`loft test` HARD-KILLS AT 300 s BY DEFAULT and the suite is close
enough that a busy box kills the run** — the message names a PARSE phase in
an unrelated file and reads exactly like the cdylib fault.
**`LOFT_TIMEOUT=1500 scripts/test.sh` is the way through it.**  ⚠ It is also
a real budget constraint on new tests: one phase's first version cost 63 s
alone and pushed the run over the cliff.

⚠ **Do not run two `scripts/test.sh` at once** — both pre-clean
`tests/actual/`, so they clobber each other and fail for no reason.
⚠⚠ **`scripts/gate.sh start` REFUSES to, which is the rule enforced
rather than documented** — and it is the entry to reach for whenever you
are not going to sit and watch the run (§ Key commands).

⚠ **Both gates run INTERPRETED, and that is not a preference** — on the
native backend `load_palette` answers 0 entries
([`QUESTIONS_FOR_LOFT.md`](QUESTIONS_FOR_LOFT.md)), which no test could see
because `loft test` runs the interpreter only.

⚠⚠ **Before believing any timing figure here, look at what else is running.**
Three sessions have now measured the suite against a busy box and two
declined to rewrite the number; both were right to.
[`docs/TOOLCHAIN.md`](docs/TOOLCHAIN.md) § The wall clock is not yours alone.

⚠⚠ **The `graphics` cdylib can take out BOTH gates, and it is a toolchain
fault every time** — *"native function not loaded"*, a 300 s hard-kill in an
unrelated PARSE phase, a `SIGABRT` at the end of a green run, or
`rust-lld: unable to find library -lloft_graphics_native`.  Not reproducing
as of 2026-08-17.  ⚠ Two tidy explanations have been FALSIFIED, so do not
re-derive them: [`docs/TOOLCHAIN.md`](docs/TOOLCHAIN.md) § The `graphics`
cdylib fault has the symptoms and the hand rebuild that works.


## Hard-won rules — [`docs/HARD_WON_RULES.md`](docs/HARD_WON_RULES.md)

**Every rule there cost a real defect to learn, and most of them describe a
test that CANNOT see the thing it appears to test.**  ⚠ The headlines are
below so the warning fires without a lookup; **the evidence, the numbers and
the dates are in the file** — go and read the section before changing the
thing it names.

### Movement + passability — [detail](docs/HARD_WON_RULES.md#movement--passability)

- **How an enemy moves today**: `wave_tick` rebuilds the distance field ONCE per tick, one field per climb limit; `enemy_tick` steps down it
- ⚠ **A robot climbs 2.0 m** (`CLIMB_REGULAR`), and the number is DERIVED: a single-hex body ramp onto a structure `H` high needs `H / 2`, so 2.0 is the interior of four constraints
- ⚠ **Rubble is a LAYER, never a repaint** (`src/height.loft`)
- ⚠ **The SURFACE is not the painted kind**
- ⚠ **Passability is TWO questions**: the field filters NODES by `can_stand` and EDGES by `can_step`
- ⚠ **A drop is free and a climb is not**, which is why `flow_build` asks `can_step(n, a)`: the sweep runs outward and the enemy walks inward
- ⚠ **You attack what you could STAND on and cannot climb**
- ⚠⚠ **THE CHASSIS FLOATS AND THE DEPTH IS THE COST** (`@D006` closed by BACKLOG C10, `@X286`)
- ⚠⚠ **A PILE IS A SURFACE ONLY ONCE IT CLEARS THE WATER** (`src/moat.loft`)
- ⚠ **ONE AI, per-class DATA**
- ⚠ **Blocked by a COMPANION → step beside; blocked by the GROUND → stand and attack** (F7b)
- ⚠⚠ **THE SIEGE FRONT IS THE WALL'S WIDTH** (`@M020`)
- ⚠ **The siege chews where the ROUTE meets the wall**, never where it is weakest

### Cost — [detail](docs/HARD_WON_RULES.md#cost)

- **The tick's budget is ~667 ms**, derived from the design's own numbers
- ⚠ **Do not reach for a standalone stopwatch**
- ⚠ **NEVER bind a `FlowField` to a local in a per-enemy path**
- ⚠ **A copy changes no behaviour, only cost**, so 490 green tests sat over a tick 25% past budget for four phases
- ⚠ **The incremental field rebuild is deliberately NOT built**

### Testing something that moves — [detail](docs/HARD_WON_RULES.md#testing-something-that-moves)

- ⚠ **A 1-hex corridor cannot tell a flow field from a fixed heading**
- ⚠ **A corridor cannot see F5c either**: on a hex AXIS the field offers ONE closer neighbour, off it TWO
- ⚠ **A wave spawns STACKED**
- ⚠ **Route every step through `lat_neighbour`**
- ⚠ **A walking test must paint the ground it walks on**
- ⚠ **A world where every source hex is at 0 m cannot tell a RISE from a destination height**
- ⚠ **"N enemies attack N hexes" does NOT gate the desire field**
- ⚠ **A MIRRORED base is not a symmetric one**
- ⚠⚠ **A gate that reads PERFECT is as suspect as one that reads wrong**
- ⚠⚠ **AND THE VACUITY CAN BE IN THE NUMBERS RATHER THAN IN THE ASSERTION** (`@M034`)
- ⚠⚠ **SEVERAL COUNTS IN ONE TEST FUNCTION ARE RANKED, NOT INDEPENDENT**
- ⚠⚠ **A CONFORMANCE GATE CANNOT SEE A PAIR THAT STOPPED TOGETHER** (`@X337`)
- ⚠⚠ **ANY QUANTITY A CONFORMANCE CHECK SUBTRACTS IS A PLACE A DEFECT CAN HIDE** (`@D008`)
- ⚠⚠ **A TIDY EXPLANATION FOR A MEASURED EFFECT IS A HYPOTHESIS, AND THE SWEEP FOR ITS EVIDENCE COSTS ONE RUN** (`@M094`)
- ⚠⚠ **A GATE AIMED AT THE MECHANISM YOU EXPECT TO BE THE HAZARD IS NOT ONE AIMED AT THE HAZARD** (`@M025`)
- ⚠⚠ **A COST GATE CAN BE A COUNT INSTEAD OF A CLOCK, AND USUALLY SHOULD BE** (`@M029`)
- ⚠⚠ **A COUNT IS PERMUTATION-INVARIANT, SO IT CANNOT SEE A MIRRORED WORLD** (`@M027`)
- ⚠⚠ **AN EMPTY ARTEFACT SATISFIES EVERY EQUALITY**
- ⚠⚠ **A SMOOTHER MEASURED ON THE THING IT SMOOTHS CANNOT SEE WHAT IT FAILS TO SMOOTH** (`@M035`)
- ⚠ **A gate whose reading is already saturated cannot see what you built**
- ⚠ **A cost gate over a world with none of the thing you changed is not a gate**

### Profiling the suite — and why the wall clock cannot do it — [detail](docs/HARD_WON_RULES.md#profiling-the-suite--and-why-the-wall-clock-cannot-do-it)

`LC_ALL=C LOFT_PROFILE=1 loft test > out.txt 2>&1`.  Method, numbers of
record and dates: [`docs/PROFILING.md`](docs/PROFILING.md).

- ⚠ **The report goes to STDERR**
- ⚠ **Read the SAMPLE COUNT, never the seconds**
- ⚠⚠ **A profile AGES, and the stale one gets quoted**
- ⚠ **A test that RE-DERIVES an expensive value a sibling already computed is the cheapest thing to find**

### Timers and epsilons — [detail](docs/HARD_WON_RULES.md#timers-and-epsilons)

⚠⚠ **A family of SIX sites, found one at a time over four plans, and
`fixstep` is what finally killed the class.**  The detail — every
measurement, in the order it was found — is in the linked section; these
are the rules it left behind.

- ⚠⚠ **A COUNT asked for in SECONDS comes back SHORT**
- ⚠⚠ **DIRECTION is not the discriminator**
- ⚠ **An epsilon whose removal leaves the suite green is a guard that cannot fire**
- ⚠⚠ **And the branch test is NECESSARY, not SUFFICIENT: a guard can be invisible at the value you SHIPPED**
- ⚠⚠ **THE INSTRUMENT IS A CROSS-PRODUCT**
- ⚠⚠ **Two agreeing instruments are not a control; the TRUE count is.** Over six exact-multiple durations the two float directions disagree at ONE and **agree while both being a tick long at FOUR**
- ⚠⚠ **In integer base units there are no longer two directions to be unsafe in**, and every epsilon in the family is **deleted rather than zeroed**
- ⚠⚠ **A measurement's resolution is not its authority**

## Relationship to loft

loft is the language + runtime; dryopea is a consumer project.
Dryopea is also the **second partner** for loft's universal
hex-world editor (loft `lib_plan 24`) — moros is the first;
dryopea drives the bug-hunt phase that hardens the shared
libraries.

When dryopea surfaces a need from loft — a language feature, a
stdlib gap, a runtime bug — **file it as a GitHub issue on
`loft-lang/loft`** (`gh issue create --repo loft-lang/loft`;
`jjstwerff/loft` redirects there).  A write-up that stays in this
repo is not filed: `QUESTIONS_FOR_LOFT.md` is dryopea's outbound
queue, not loft's inbox.

The flow, in order:

1. Cut the minimal reproducer into
   [`loft_repros/`](loft_repros/README.md) and check it fails
   standalone on the backends you claim.
2. `gh issue create` with the repro **inline** in the body —
   dryopea is a separate repo, so a link into `loft_repros/` is
   not self-contained.  Label it: `bug` / `enhancement`, plus
   `sev:*`, `area:*`, `wa:*` and `hit-by:dryopea`
   (`gh label list --repo loft-lang/loft` for the set).  Search
   open AND closed issues for the shape first.
3. Record it in [`QUESTIONS_FOR_LOFT.md`](QUESTIONS_FOR_LOFT.md)
   under **Submitted** with the issue link, per that file's own
   Open → Submitted → Resolved convention.

Do **not** fix it locally by patching loft from this repo; loft
has its own contribution flow.  Internal-to-dryopea bugs go in
[`PROBLEMS.md`](PROBLEMS.md) with `@D<NNN>` IDs.

## Key commands

dryopea uses the **installed** `loft` binary — **`loft` on PATH, which is
`~/.local/bin/loft`**.  ⚠⚠ This said `/usr/local/bin/loft` until 2026-08-18 and
that path is a DIFFERENT, OLDER binary on this box: both report
`loft 2026.8.0`, so **the version string cannot tell them apart and only the
mtime can**.  ⚠ It matters — plan 20 A2 spent a session blocked on a heap
corruption that the PATH binary had while `/usr/local/bin`'s predecessor also
had it, and a rebuild during the session fixed it silently
([loft#969](https://github.com/loft-lang/loft/issues/969)).  **Check
`which loft` and its mtime before believing any toolchain symptom.**  There is no local loft build step: the
libraries it depends on resolve from the loft package registry
via `loft.toml` + `loft.lock`, so no `--lib` path is passed
anywhere.

```bash
# ⚠⚠ RUN THE GATES DETACHED — the way to do it when you are not going to
# sit and watch.  `scripts/test.sh` takes MINUTES on a busy box, and
# polling its log costs a look a minute and answers "still running" most
# of them.  `start` returns at once; `wait` blocks ONCE and then prints
# the FAILING ASSERTIONS rather than the log; `status` answers without
# waiting and re-reads the PID, so a run that was OOM-killed reports DIED
# instead of hanging a waiter for ever.
#   ⚠ `start` also REFUSES a second run while one is going, which is
#   § Do not run two `scripts/test.sh` at once enforced rather than
#   documented.  Modelled on loft's `scripts/ci-run.sh`.
scripts/gate.sh start          # or: make gate
scripts/gate.sh wait           # or: make gate-wait   ← launch in the BACKGROUND
scripts/gate.sh status         # or: make gate-status
scripts/gate.sh report         # the last run's failures again
GATES=test scripts/gate.sh start        # test only; validate / full also
# Run dryopea's test suite (canonical entry — DO NOT run `loft test` directly).
# ⚠ Fine in the FOREGROUND when you mean to wait for it; use gate.sh otherwise.
scripts/test.sh

# Play every tests/scripts/*.keys and gate on what they measure —
# the SECOND gate (plan 08 V4).  Prints each measurement beside its
# band, writes a PNG per `snap` into shots/, exits non-zero on a
# reading out of band.  `make validate` is the same thing.
scripts/validate.sh                  # all of them (~11 s)
scripts/validate.sh paint-a-base     # just one, while iterating

# Draw every tests/gl/*.keys through REAL GL and classify the frame —
# the THIRD gate (plan 25 M3).  Needs xvfb; `validate.sh` deliberately
# does not, so a machine without it still runs the 654.  Captures land
# in shots/gl-*.png.  `make validate-gl` is the same thing.
scripts/validate_gl.sh               # both fixtures
scripts/validate_gl.sh the-ground    # just one

# Run the game / editor (opens a 960x720 GL window on the C native
# backend; P toggles play; `make play-native` runs `--ship`).
make play
# One of the four maps in maps/ (BACKLOG A2) — repo content.  ⚠ Three are
# BASES; `the_flats_04` is 65 hexes square and is ROOM (plans/34 D0).
make play MAP=starter_01
# Open one of the 50 `.keys` scenarios as a live starting position
# (BACKLOG A1).  ⚠ `script=`, never `--script` — loft strips a leading
# `--` argument as its own and the entry would open a MAP of that name.
make play SCRIPT=a-base-that-plays-its-list
make play SCRIPT=tests/gl/an-island.keys

# The game as a download that needs no loft (~2 min), and whether it runs.
# CI does both on macOS, Linux and Windows for every PR and push to main
# (.github/workflows/binaries.yml), with loft's newest daily build.
make dist
make dist-smoke

# Rebuild the authored maps from their `.keys` sources (BACKLOG A2).
# ⚠⚠ NOT a gate — it WRITES maps/*.json, which are COMMITTED, because
# `make play MAP=` loads them and a fresh checkout has no build in it.
# `make maps` / `make maps MAP=starter_01` are the same thing.
scripts/build_maps.sh
scripts/build_maps.sh starter_01

# Parse-check a single .loft file without running it (`make check FILE=…`).
loft --check src/<file>.loft
loft --check src/dryopea.loft
loft --check src/main.loft                          # the entry check

# Inspect a dependency's public API (never guess a signature)
loft api                 # every reachable library + its path
loft api graphics        # one library's full public surface
```

`scripts/test.sh` is the canonical test runner.  It:
- Creates `tests/actual/` — it is gitignored, so a fresh
  checkout does not have it, and neither `save_png` nor the file
  writer creates parent directories.  Without it every write
  silently goes nowhere and the golden tests fail as a
  "mismatch" against a file that was never written.
- Pre-cleans `tests/actual/*.png` and `tests/actual/*.json`
  between runs so stale artefacts can't masquerade as current.
  **Running `loft test` directly skips this** and leaks a save
  file into the next run's cold-start assertions.
- Invokes `loft test` against the dryopea `tests/` directory,
  with warnings VISIBLE (the suite is kept warning-clean).
- Exit code 0 = all green; non-zero = failures (the loft test
  runner surfaces assertion failures as FAIL since `@P367`
  shipped on the loft side).

### Relative paths resolve against the PROGRAM's directory

A relative path in a `.loft` file resolves against
`source_dir()` — the directory of the program entry, not the
process cwd, and not the directory of the file containing the
`file()` call.  Under `loft test` the entry is the test file, so
`source_dir()` is `tests/`.

dryopea's paths (`examples/palette.json`, `tests/golden/…`,
`maps/…`) are all repo-root-relative, so every entry point
declares the **`#cwd`** directive at the top of the file, before
the first declaration.  That restores cwd-relative resolution,
and both `scripts/test.sh` and the `Makefile` run from the repo
root.  A new test file needs `#cwd` or its palette load and
golden compare will silently miss.

⚠ **`#cwd` is legal only in a program ENTRY.**  A file carrying it
cannot be `use`d as a library — the import fails to parse with
`Syntax error: unexpected '#' at <file>:1:2`, and the aggregator
goes red naming the importer rather than the directive.  So an
entry point cannot also be an aggregator member, which means it is
compiled by nothing and every entry must stay a shell with no
decisions in it: `main.loft` over `editor_step.loft`,
`validate_main.loft` over `validate.loft`.

## Architecture — src/ layout

⚠⚠ **This is a ONE-LINE INDEX.  The full listing — what each file owns,
the trap in it, and the key data structures — is
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).**  Read that file's entry
before editing any file below; each `.loft` file's own header is the
source of truth and the listing is a navigational summary of it.

| File | Owns |
|---|---|
| `dryopea.loft` | the library aggregator |
| `main.loft` | the interactive entry, the GL shell |
| `editor_step.loft` | **the editor's input seam** |
| `play.loft` | **the game's seam** |
| **`fixstep`** (library) | ⚠⚠ **a PACKAGE, not in `src/`** |
| `play_view.loft` | **what a live session LOOKS LIKE** |
| `bindings.loft` | **the ONE key table** |
| `script.loft` | the `.keys` script runner and its whole vocabulary |
| `scenario.loft` | **a `.keys` scenario opened as a live STARTING POSITION** |
| `validate.loft` / `validate_main.loft` | the SECOND gate: sweep `tests/scripts/`, sum the measurements, report the FIRST failure |
| `maps.loft` / `mapbuild_main.loft` | **a MAP, as repo content** |
| `editor_view.loft` | `render_editor_frame` |
| `measure.loft` | frame measurement |
| `golden.loft` | `assert_golden` |
| `compare.loft` | `state_diff` |
| `emit.loft` | write a situation down as `.keys`, plus `crop_keys` |
| `reduce.loft` | cut a fixture to what a behaviour needs, against a predicate |
| `lattice.loft` | **THE lattice** |
| `relabel.loft` / `convert.loft` | plan 09's old-label → new-label bijection, and the `.keys` converter |
| `camera.loft` | `EditorCamera` + `camera_update` |
| `render_camera.loft` | **the GAME's camera** |
| `ground_mesh.loft` | **the GROUND, as triangles** |
| `mesh_chunks.loft` | **the mesher's DOMAIN** |
| `ground_gl.loft` | **the ground, DRAWN** |
| `gl_gate.loft` / `gl_gate_main.loft` | **the THIRD gate** |
| `mesh_crc.loft` | **do two mesh builds agree?** |
| `painted.loft` | `PaintedHex` / `PaintedWorld`: what was painted, and the seeded land under it |
| `palette.loft` | `GroundType` + `load_palette` + `GROUND_RUBBLE` |
| `markers.loft` / `marker_file.loft` / `marker_render.loft` | the marker layer, its save format and its drawing |
| `map_file.loft` / `save.loft` | the save record (6 fields) |
| `render.loft` | the software rasteriser over `graphics::Canvas` |
| `build.loft` | **THE BUILD ORDER** |
| `persist.loft` | **A PLANET** |
| `errand.loft` | **A ROBOT GOING ABOUT ITS BUSINESS** |
| `poi.loft` | **A PLACE THAT OWNS MOBS** |
| `skill.loft` | **CREW SKILLS** |
| `endure.loft` | **ENDURANCE** |
| `jammer.loft` | **THE JAMMER SWITCH** |
| `task.loft` | **A JOB, and which one a crew member goes to** |
| `trap.loft` | **A TRAP THAT DOES NOT AUTOMATICALLY RESET** |
| `moat.loft` | **A MOAT** |
| `font.loft` | **THE FONT** |
| `picker.loft` / `hud.loft` / `editor_mode.loft` / `chunks.loft` / `history.loft` | palette UI, HUD (⚠ and **the ONE number the game shows**) |
| `spawn.loft` | **the tick** |
| `waves.loft` | the authored wave list, its lull, and what a wave is MADE OF |
| `flow.loft` | the distance field |
| `passable.loft` | may a class MOVE here? |
| `occupancy.loft` | who is standing where this tick |
| `height.loft` | the RUBBLE layer |
| `damage.loft` | what a structure has TAKEN, bracing, and `break_structure` |
| `tower.loft` | towers |
| `wallet.loft` | the run's budget, and `wallet_broke` |
| `scramble.loft` | **THE RUN'S ENDING, and the only one there is** |
| `vehicle.loft` | the PLAYER |
| `landing.loft` | **WHERE THE BASE GOES** |
| `land.loft` | **A SEEDED WORLD, and the tiles of it round the vehicle** |
| `places.loft` | **what the robots built: mines, works, factories, yards, and the ways between** |
| `trees.loft` / `trees_view.loft` | **the great trees: grown over the land, in the way, and drawn as bark** |
| `ways_view.loft` | **roads and railways, DRAWN** |
| `bores.loft` | **what runs under the land and over it: tunnels, mines and bridges, and riding in them** |
| `works.loft` / `works_view.loft` | **the buildings of the robots: where they stand, their faces, and drawn** |
| `ride.loft` | **THE RIDER: a smooth place and heading over the hexes** |
| `land_view.loft` | **the seeded world, DRAWN: sun, haze, far land, sea** |
| `cliff.loft` | **cliffs as straight walls in 24 directions** |
| `model.loft` / `model_gl.loft` / `model_view.loft` | **a model in its own colours on a rig, drawn; and who is drawn as one** |
| `hoverbike.loft` | **the vehicle, built from `assets/models/hoverbike.json`** |
| `helper.loft` | the NPC crew |
| `carry.loft` | one record per carryable thing, with an `owner` |
| `part.loft` | **what an entity IS** |
| `catalogue.loft` | **what each entity is MADE of** |
| `part_mesh.loft` | **a part, as TRIANGLES** |
| `pose.loft` | **the pose comes from the SIMULATION** |
| `entity_view.loft` | **the ROSTER, as triangles** |
| `entity_gl.loft` | **the entities, DRAWN** |

## Important conventions

### Hex convention

**Pointy-top, odd-r offset** — `hex_grid`'s convention, which every
`hex_*` library and moros already speak.  `src/lattice.loft` is the
layer and it DELEGATES to `hex_grid`, so dryopea cannot drift from the
ecosystem: there is no second implementation to drift with.  Plan 09
converted everything and **C6 deleted the axial layer entirely** —
`src/world.loft` is gone, and `grep` finding `hex_offset`,
`cube_round_axial`, `hex_to_world`, `world_to_hex` or `visible_hexes`
anywhere means someone resurrected it.

`q` is a COLUMN and `r` is a ROW.  Odd rows sit half a hex EAST of
even ones, so a neighbour's delta depends on `r & 1` — which is why
⚠ **nothing may step a coordinate except `lat_neighbour`**, and why
there is deliberately no constant `(dq, dr)` table to reach for.

HEX_DIAMETER = 1.5 m vertex-to-vertex; one `hex_grid` unit is one
dryopea circumradius (0.75 m), so centre-to-centre is
HEX_FLAT_TO_FLAT = 1.299038.

World +y grows **south** (same direction as canvas +y); there is no
y-flip in the render path.  ⚠ `hex_grid`'s frame has +y NORTH, so
`lat_to_metres` / `lat_from_metres` / `lat_corner_*` NEGATE y — that
is what makes its compass true on dryopea's screen (direction 0 = E,
1 = SE, 2 = SW, 3 = W, 4 = NW, 5 = NE).  The metre round-trip cannot
see a consistent flip; `tests/09_c3_geometry.loft`'s sign check is
what gates it.

⚠ **The axial arithmetic survives in exactly one place** —
`tests/09_c2_relabel.loft`'s oracle — because `relabel_hex`'s DOMAIN
is axial (every coordinate dryopea ever wrote to disk) and a
bijection cannot be proved from one side.  Take an axial reference
from there if you ever need one; do not recreate a module.

⚠ **dryopea follows `hex_grid`'s COMPASS** (project owner,
2026-08-13).  The library documents "r increases upward" and names
direction 5 `NE` while placing row `r+1` at larger y; dryopea's +y is
south.  So `lat_to_metres` / `lat_from_metres` / `lat_corner_metres`
**negate y**, and direction 5 really is north-east on screen.  The
negation lives in the lattice→metres conversion, beside the metre
scale — the two things `hex_grid` cannot know.
⚠ The cost is accepted, not overlooked: **maps authored before C3/C5
render vertically MIRRORED**, and C5 added no compensating flip — a
map that came back looking the same would have meant the compass never
moved.  ⚠ Corner WINDING reversed with it (counter-clockwise in
`hex_grid`'s frame, clockwise in dryopea's); consecutive corners are
still adjacent and one side apart, which is all a convex fill needs.

### Naming

- Functions, variables: `lower_case`
- Types, structs, enums: `CamelCase`
- Constants (file-scope): `UPPER_CASE`
- Loop variables prefixed per function (`tslr_w`, `tpi_pal`)
  to dodge the flat-namespace gotcha
- `dryopea_*` save path is local-cwd-relative + gitignored

### Test discipline (moros-style)

- Factories for state construction (`camera_default()`,
  `painted_empty()`, `picker_default(path)`).
- Pure tick functions: `camera_update(c: &EditorCamera, input: InputState)`.
- `InputState` is a struct of named boolean fields, not a flag
  bitmask.  Tests construct it directly + assert on field changes.
- Golden-image tests via `assert_golden(cv, name)` — render to
  Canvas, write to `tests/actual/<n>.png`, compare bytes to
  `tests/golden/<n>.png`.  Bootstrapping a new golden: run, FAIL,
  review `tests/actual/<n>.png`, copy to `tests/golden/<n>.png`.
  ⚠ **A golden depends on BOTH the geometry and the coordinate
  labels**, so plan 09 could not move them once: C3 changed the
  geometry and C5 the labels, and in between a ring rendered as a
  lopsided blob.  They were rebaselined ONCE, in C5c, on a
  self-consistent system — see
  [`tests/golden/README.md`](tests/golden/README.md).  A golden is
  a review aid, not the drawing's gate: the exact ones live in
  `tests/09_c3_geometry.loft`.
  ⚠ **A golden AGREES WITH A SHEAR.**  Rebaseline it and it certifies
  whatever the code now draws, so it cannot gate a coordinate or
  geometry change at all — that needs an independent ORACLE (plan 09
  used `hex_grid` itself).  A golden that was rebaselined during the
  change under test has verified nothing; it is how moros#10 survived.

### Loft language notes

Living language conventions and dryopea-specific rules.  The historical
`loft#` defects dryopea worked around before loft 2026-12 (`#852`,
`#866`, `#873`, `#876`, `#877`, `#880`, `#883`, `#894`, `#914`, `#915`,
`#918`, `#935`, `#955`, `#962`, `#974`) are all closed upstream — see
[`docs/LOFT_GOTCHAS.md`](docs/LOFT_GOTCHAS.md) for what remains.

- **Value returns copy; `-> &T` / `-> const &T` returns a place.**  A
  `-> Struct` helper returns an independent copy (mutating it triggers
  `warning[lost-write]`); declare `-> &Struct` / `-> const &Struct`
  (`wave_enemy_at`, `wave_crew_at`, `tower_at`, `cargo_at`,
  `partset_get`, `field_of`) when callers read or write a container
  element in place without copying.  Note: in a nullable `-> &T?` vector
  accessor, prefer the single-exit `v[if i < 0 { len(v) } else { i }]`
  form over an early `return null;`.
- **A struct stored in a FIELD of another struct is a copy**
  (`advice[avoidable-copy]`).  A struct passed as a parameter, or
  projected out of a struct/vector slot, views in place.
- **Partial struct literals emit `advice[omitted-field-zero]`** unless
  fields declare defaults — build from `*_empty()` factories, and keep
  neutral flags zero-valued (`top_removed`, `spent`, `off`).
- **JSON-cast limits lifted (`@M088`):** `MapFile`'s six-field cap and
  `waves.json`'s classless wave list are no longer constrained by the
  compiler.
- **A zero-argument function in a TEST FILE is collected as a test** —
  do not add zero-argument helpers to `tests/*.loft`.
- **`ticks()` is loft's clock builtin** — do not shadow `ticks` with a
  parameter or local name in timing code.

### Save path

The interactive editor saves to `dryopea_save.json` in the
cwd.  Tests write to `tests/actual/*.json` (also gitignored).
Both paths are blown away between runs by `scripts/test.sh`.

⚠⚠ **A PLANET is the third save path** (BACKLOG B3,
[`src/persist.loft`](src/persist.loft)): `make play PLANET=kepler` opens
`dryopea_planets/<planet>/<player>/world.json`, gitignored, and a wall you
built is there when you come back.  ⚠ `maps/` is the opposite and
deliberately so — a MAP is committed content, a planet is what your play
turned one into.

**Eventual destination:** store-backed persistence via `store_persist_copy`
+ `.dschema` schema verification (`store_persist_bind` was retired in
loft 2026-11).  ⚠⚠ **`ROADMAP.md`'s "one-line annotation" prediction was
FALSIFIED** (`@M052`): `.dschema` now verifies the on-disk schema, and
adopting `store_persist_copy` cleanly still wants `EditorState`
restructured so the world lives in its own store-owning container rather
than inline beside editor-only fields such as undo history.  **Don't take
the manual binary `file()` + `#read` detour** — it's strictly worse than
the JSON we have today.

### Plan structure

dryopea follows **moros's plan conventions** — see
[`plans/README.md`](plans/README.md) for the binding, and
[`plans/_TEMPLATE.md`](plans/_TEMPLATE.md) to start one.  The
essentials:

- **Layout is FLAT**: `plans/<NN>-<slug>/`.  There is no
  `future/` · `finished/` · `deferred/` — lifecycle is a field
  in the plan's own `## Status` section, so a plan that ships
  does not move on disk and invalidate every link to it.
- **Never renumber existing plans.**  New plans take the next
  unused integer.  Numbering carries no priority —
  `plans/ROADMAP.md` carries the ordering.
- **Most work is not a plan.**  A plan earns its directory only
  when the work is genuinely multi-phase; cap active plans at
  2–3.  See § Pick the lightest workflow that fits.
- Every phase names a **gate** — how you *see* it works.
  "It compiles" is not a gate.
- Value tags `S/R/G/F/U/C/Q/N` and effort letters
  `XS/S/M/MH/H/VH`, the same letters as moros and loft.

## Plans, ROADMAP, docs

```
plans/          one directory per multi-phase plan, flat: `<NN>-<slug>/`.
                ⚠⚠ **BACKLOG.md is the concrete, UNORDERED list of things to
                build** — grouped by what each unblocks, never by priority
                (owner, 2026-08-26).  ROADMAP.md keeps the dependency order;
                the two are complements, and the absence of an order in
                BACKLOG.md is deliberate.
                README.md carries the conventions + the index (value,
                effort, lifecycle, one line each); _TEMPLATE.md starts a
                new one; ROADMAP.md carries the feature ordering across
                5 tiers; DEFERRED.md parks them.
                ⚠ Each plan's own `## Status` is the SOURCE OF TRUTH.
                Never keep a second copy of per-phase state here or in
                the index — it drifts, and the copy is what gets read.

docs/           ⚠ **listed once, in § Documentation index below** — a
                second copy of this listing is the one that drifts, and this
                one had grown three EXPLORATION.md rows saying three things.

PROBLEMS.md             — dryopea-internal bugs (@D-prefixed; ⚠ nothing is
                          open; @D010, the mountains twice too high, closed 2026-12-28 —
                          @D002 and @D006 were the last two and BACKLOG C7 and C10
                          closed both on 2026-08-28, and @D007 was found and fixed
                          the same day — a dropped BEACON round-tripped as a WRECK,
                          because a writer and its reader are a PAIR and nothing in
                          the corpus had ever produced the value.  @D008 likewise, on
                          2026-08-28 — a mob that turned at an anchor MID-TICK had no
                          field for the next leg and its hexes went to `slip`, which
                          the conformance gate ABSORBED because the rule is read at
                          `now - slip`.  ⚠⚠ @D006 is the one worth
                          reading: it called itself "not a patch" and predicted
                          `tests/11_f6` would go red, and NEITHER held — it moved
                          not one of 833 measurements, while the thing that DID
                          need deciding was invisible to every gate)
QUESTIONS_FOR_LOFT.md   — outbound queue to loft (Open / Submitted / Resolved)
README.md               — public project intro
loft.toml               — package manifest (depends on graphics)
```

## Loft consumer relationship + library dependency

**Reuse is the rule.**  Do not write a dryopea-local version of
a routine a library already provides, and do not work around a
library bug with a private copy — fix it upstream (or file it)
and consume the release.  Libraries are owned by their
first-class projects; dryopea may ADD to them under their
existing contract, which is the right move when dryopea needs
something adjacent to what a library already does.

**Always check the real surface before writing against a
library** — `loft api <name>` prints its full public API, and
`.loft/api/<name>.api` holds the generated stubs.  Never guess a
signature.

- **Today:** all dependencies (`graphics`, `gridmesh`, `input`,
  `hex_grid`, `mesh3d`, `imaging`, `fixstep`, `hex_body`) resolve from
  the loft package registry (`loft.toml` + `loft.lock`).
  ⚠ **`input` ships a PARKED banner that is STALE.**  Its header
  says it is blocked on loft `@P391` (`input_new`'s state in
  CONST_STORE under a cross-package call, so writes through
  `&InputState` panic).  It is not: dryopea consumes it from plan 09
  I1, and `input_new` / `input_tick_from_state` /
  `input_set_bindings` all work interpreted.  Probe it again before
  believing either the banner or this note.
- **The shared hex substrate now EXISTS as published libraries.**
  What the docs still call `lib_plan 24` shipped as the `hex_*`
  family in the registry: `hex_field` (exact-integer hex cell
  sets + outlines — the base), `hex_grid` (geometry: axial/pixel,
  neighbours, distance, corners), `hex_shape` (line / box / arc),
  `hex_form`, `hex_place`, `hex_draw`, `hex_edge`, `hex_way`,
  `hex_roof`, `hex_fit`, `hex_recover`, `hex_world` (sparse
  32×32-chunk world model with binary save/load), `hex_terrain`,
  `hex_body`.  moros additionally carries `moros_map` /
  `moros_render` / `moros_sim` / `hex_editor` / `hex_mesh` in
  `../moros/lib/`.
- **Convention mismatch — SETTLED 2026-08-12: dryopea adopts the
  libraries' convention.**  The question was which lattice is
  authoritative.  Answer, from the source: the entire `hex_*`
  family and `moros_map` are **pointy-top, odd-r offset** —
  `hex_grid` calls it "THE CONVENTION (shared with moros — the
  single executable source of it)", `hex_field`'s neighbour table
  is "odd-r offset, same SET as `hex_grid::hex_neighbor`", and
  `moros_map` carries a fixed bug from applying axial cube
  distance to odd-r coords (moros#10).  Plan 07's note that
  moros_map is axial was the stale one, and dryopea's
  **axial flat-top** was the odd one out.
  **The decision (project owner, 2026-08-12): dryopea converts**
  — one lattice across the ecosystem, and it is not the libraries
  that move.  **[Plan 09](plans/09-lattice-conversion/README.md)
  executed it and is complete** (2026-08-13), so § Hex convention
  describes what the code does today; the ask for a second
  `gridmesh` layout was withdrawn on the strength of it
  ([loft-libs-graphics#24](https://github.com/loft-lang/loft-libs-graphics/issues/24)).
- **Plans 06 and 07 should be re-read against this.**  Both were
  written waiting on an extraction that has since happened, so
  their "blocked on lib_plan 24" framing is stale.

## Documentation index

⚠ **One line per document — what it is FOR, never what it says.**  The
argument, the warnings and the numbers belong to the document itself; a
second copy here is the one that drifts.

| File | Topic |
|---|---|
| [README.md](README.md) | Public-facing project intro |
| [docs/READING_BY_GOAL.md](docs/READING_BY_GOAL.md) | ⚠ **§ Reading by goal in full** |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | ⚠ **The full `src/` layout** |
| [docs/HARD_WON_RULES.md](docs/HARD_WON_RULES.md) | ⚠⚠ **Every rule that cost a real defect to learn, with the measurement that produced it.**  § Hard-won rules carries the HEADLINES; this is the evidence |
| [docs/PLAYING.md](docs/PLAYING.md) | ⚠ **How to play what exists** |
| [docs/STATUS_NARRATIVE.md](docs/STATUS_NARRATIVE.md) | Where the game is, plan by plan, with the measurement each one closed on |
| [docs/STATUS.md](docs/STATUS.md) | What exists today, one line per shipped phase |
| [docs/TOOLCHAIN.md](docs/TOOLCHAIN.md) | ⚠⚠ **How the gates go red for reasons that are not defects** |
| [docs/EXAMPLES.md](docs/EXAMPLES.md) | ⚠ **The worked-example convention** |
| [docs/PROFILING.md](docs/PROFILING.md) | How to profile the suite, the numbers of record and their date |
| [docs/LOFT_GOTCHAS.md](docs/LOFT_GOTCHAS.md) | Every loft behaviour dryopea works around |
| [docs/FORMAL.md](docs/FORMAL.md) | ⚠⚠ **What a formal RULE is, and the system that generates from one** (`@X327`, `@X328`) |
| [docs/DECISIONS.md](docs/DECISIONS.md) | ⚠ **The greppable INDEX** |
| [docs/DESIGN.md](docs/DESIGN.md) | Master design |
| [docs/SETTING.md](docs/SETTING.md) | Fiction |
| [docs/DESIGN_HISTORY.md](docs/DESIGN_HISTORY.md) | 2023 prototype seeds, and where each one was routed |
| [docs/PROGRESSION.md](docs/PROGRESSION.md) | ⚠⚠ **REWRITTEN 2026-08-26** |
| [docs/EXPLORATION.md](docs/EXPLORATION.md) | ⚠⚠ **Exploration IS scouting** |
| [docs/ROBOT_ECONOMY.md](docs/ROBOT_ECONOMY.md) | ⚠ DESIGN, not built |
| [docs/WORLDGEN.md](docs/WORLDGEN.md) | ⚠ DESIGN, not built |
| [docs/ERRANDS.md](docs/ERRANDS.md) | ⚠ DESIGN, not built |
| [docs/PUZZLES.md](docs/PUZZLES.md) | ⚠⚠ **Puzzles come from the WORLD MODEL, never from obstacles** (owner, 2026-08-30) |
| [docs/MATERIALS.md](docs/MATERIALS.md) | ⚠ DESIGN, not built |
| [docs/ENEMY_MOVEMENT.md](docs/ENEMY_MOVEMENT.md) | Enemy movement |
| [docs/GROUND_TYPES.md](docs/GROUND_TYPES.md) | Palette spec |
| [docs/NUMBERS.md](docs/NUMBERS.md) | Guide to `examples/numbers.json` |
| [docs/PARTS.md](docs/PARTS.md) | ⚠ **Entity art** |
| [docs/RENDERER.md](docs/RENDERER.md) | ⚠ **The camera and the pipeline** |
| [docs/PROXY_ART.md](docs/PROXY_ART.md) | Placeholder shapes |
| [assets/README.md](assets/README.md) | ⚠ **The binary content the running game loads** |
| [maps/README.md](maps/README.md) | ⚠ **The three authored bases and the one that is not one**, what each teaches, and how to add one |
| [loft_repros/README.md](loft_repros/README.md) | Minimal reproducers for loft bugs |
| [plans/README.md](plans/README.md) | Plan conventions (moros-style) + the index |
| [plans/_TEMPLATE.md](plans/_TEMPLATE.md) | Template for a new plan |
| [plans/ROADMAP.md](plans/ROADMAP.md) | Comprehensive feature roadmap (5 tiers) + § The critical path |
| [plans/BACKLOG.md](plans/BACKLOG.md) | ⚠⚠ **Concrete things to build, deliberately UNORDERED** |
| [PROBLEMS.md](PROBLEMS.md) | Dryopea-internal bugs (`@D<NNN>`) |
| [QUESTIONS_FOR_LOFT.md](QUESTIONS_FOR_LOFT.md) | Outbound queue to loft (Open / Submitted / Resolved) |

## Reading by goal

⚠⚠ **The rows below are the ROUTER — goal, destination, and a flag where
the answer is likely to be *no*.  The ARGUMENT behind each one — the
warning, the measurement, the decision code — is
[`docs/READING_BY_GOAL.md`](docs/READING_BY_GOAL.md), which carries the
same rows in full.**  Read that file's row before doing the thing a row
names; most of them exist because somebody did it without reading.

### The game, and whether an idea belongs in it

| Goal | Start here |
|---|---|
| Understand the game | [README.md](README.md) → [`docs/DESIGN.md`](docs/DESIGN.md) § What kind of game this is |
| Understand the fiction | [`docs/SETTING.md`](docs/SETTING.md) |
| Understand the END GAME | [`docs/DESIGN.md`](docs/DESIGN.md) § The end game |
| Understand the DIFFICULTY CURVE's shape | [`docs/DESIGN.md`](docs/DESIGN.md) § It shoots TOWERS |
| Judge whether a new MECHANIC belongs | [`docs/DESIGN.md`](docs/DESIGN.md) § What kind of game this is |
| Judge whether DEEP-LORE content belongs | [`docs/DESIGN.md`](docs/DESIGN.md) § And the DEEP layers are what keep it a tower defence |
| Add a SETTING, an option, a config or a mode | [`docs/DESIGN.md`](docs/DESIGN.md) § 11 |
| Ask about a TUTORIAL, onboarding, tooltips or a hint system | [`docs/DESIGN.md`](docs/DESIGN.md) § There is NO TUTORIAL |
| Add a KEY BINDING, or a mechanic that needs explaining | [`docs/DECISIONS.md`](docs/DECISIONS.md) (`@X139`) |
| Add something to the HUD | [`docs/DESIGN.md`](docs/DESIGN.md) § HUD |
| Put a signal in the WORLD instead of on the HUD | ⚠⚠ **Measure whether it is in the DEFAULT frame first** (`@M064`) |
| Ask why dryopea has PUZZLES, or judge a logistics/blocking idea | [`docs/PUZZLES.md`](docs/PUZZLES.md) (`@X351`, `@X352`) |
| Add a RAIL, a train, a siding or anything that carries matter | [`docs/PUZZLES.md`](docs/PUZZLES.md) § Rails and trains (`@X353`, `@X356`) |
| Design a base site that is not flat ground | [`docs/DESIGN.md`](docs/DESIGN.md) § Trees as terrain |
| Find a mechanic that is designed but NOT built | [`docs/DESIGN.md`](docs/DESIGN.md) + [`plans/ROADMAP.md`](plans/ROADMAP.md) |
| Cite a design decision, or find where one was made | [`docs/DECISIONS.md`](docs/DECISIONS.md) |
| Find TWO implementations of one rule, or ask whether to merge them | ⚠⚠ `scripts/rules.sh --review` (`@X329`) |
| Find every site that enforces a RULE | `scripts/rules.sh sites @FR-M-Sidestep` |
| Write down a RULE, or ask what one IS | [`docs/FORMAL.md`](docs/FORMAL.md) (`@X327`) |
| Adopt the rule system, or raise the citation COUNT | ⚠⚠ **DO NOT** ([`docs/FORMAL.md`](docs/FORMAL.md) § Resolution GATES, `@X328`) |
| Trust a count from a new instrument | ⚠⚠ **Not until it has been wrong once** (`@X328`) |
| Count the sites that re-assert a RULE | ⚠⚠ **grep its tag** |
| Find where an OLD idea of the owner's went | [`docs/DESIGN_HISTORY.md`](docs/DESIGN_HISTORY.md) §§ 4-5 |

### Progression, the crew, and what they say

| Goal | Start here |
|---|---|
| Judge a PROGRESSION idea (upgrades, unlocks, XP, stats) | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) |
| Ask why a stat or an upgrade is ALLOWED now | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P6 |
| Add a crew SKILL, or ask what one is allowed to change | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2 |
| Ask HOW a crew member improves, or add a skill to the lattice | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2a |
| Set an advancement RATE, or ask how fast a crew member improves | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2a2 |
| Ask how a player GETS a good crew member | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2b |
| Author the STARTING crew, or ask why the player cannot choose them | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2b |
| Ask WHO the starting pair are, or write a line for one of them | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2b § WHO THEY ARE (`@X291`) |
| Add a RELATIONSHIP, loyalty or affinity mechanic | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2e |
| Ask what happens to a helper LEFT BEHIND, or whether crew move between players | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2e |
| Ask what the CREW say, or add a line of dialogue | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2c |
| Ask WHO speaks, or when a crew remark fires | [`docs/DECISIONS.md`](docs/DECISIONS.md) (`@X142`) |
| Ask whether a crew member may be WRONG | [`docs/DECISIONS.md`](docs/DECISIONS.md) (`@X147`) |
| Ask what a crew member is allowed to KNOW | [`docs/DECISIONS.md`](docs/DECISIONS.md) (`@X150`) |
| Write a crew member's LINE, or give a class a voice | [`docs/DECISIONS.md`](docs/DECISIONS.md) (`@X157`) |
| Deliver LORE, or ask how the player ever learns the setting | [`docs/DECISIONS.md`](docs/DECISIONS.md) (`@X152`) |
| Add a DIALOGUE UI, a topic menu or a conversation system | [`docs/DECISIONS.md`](docs/DECISIONS.md) (`@X156`) |
| Add anything to the POST-MISSION screen, or ask what a debrief may say | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2f |
| Ask how a player DISCOVERS an advanced option | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2f |
| Ask who does a job, or whether helpers pick their own work | `src/task.loft` + [`plans/29`](plans/29-the-crews-own-work/README.md) |
| Send a crew member somewhere, or ask why the search ignores them | `src/helper.loft::helper_drive` |
| Widen the DEFAULT's radius, or make the crew cleverer | ⚠⚠ **Read `@X295` first** |
| Direct a crew member, or ask what a REMIT costs | `src/task.loft` + `@X297` |
| Ask who does a job when nobody is looking | [`docs/DESIGN.md`](docs/DESIGN.md) § 9 |
| Judge a task-assignment, priority-list or automation idea | [`docs/DESIGN.md`](docs/DESIGN.md) § 9 |
| Ask whether the game may GATE content, or balance the first mission | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P0c |
| Design a RANDOM element, or ask why exploration does not go stale | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P1d |

### Exploration, the economy, and the station

| Goal | Start here |
|---|---|
| Design EXPLORATION, or judge a scouting idea | [`docs/EXPLORATION.md`](docs/EXPLORATION.md) |
| Author a FIND, or ask what one pays | `object <q> <r> find <points> <owner>` + `@X349` |
| Ask why a find has to be found EARLY | [`docs/EXPLORATION.md`](docs/EXPLORATION.md) § X2c |
| Judge whether a SORTIE is worth taking, or price exploration at all | `tests/scripts/a-find-nobody-fetched.keys` + its two partners (`@M092`) |
| Judge whether a base LAYOUT is worth anything, or price the racing line | `tests/scripts/a-base-drawn-in-tight.keys` + `a-base-drawn-out-wide.keys` and their two no-tower nulls (`@M093`) |
| Judge whether a WALL is worth building where a TOWER stands behind it | `@M094` |
| Ask why a BUILD accelerant cannot be priced, or propose one | ⚠⚠ **`@X022`'s recon window is FREE AND UNLIMITED** (`@M092`) |
| Ask what CLOCKS a run, or why the player must be efficient | [`docs/EXPLORATION.md`](docs/EXPLORATION.md) § X2d |
| Ask how the player learns the PERMIT window, or what the military say | [`docs/EXPLORATION.md`](docs/EXPLORATION.md) § X0b |
| Ask what a new player's FIRST FIFTEEN MINUTES are | [`docs/EXPLORATION.md`](docs/EXPLORATION.md) § X0b |
| Ask what a wreck is MADE of, or add a material / weapon / machine | [`docs/MATERIALS.md`](docs/MATERIALS.md) |
| Judge a POWER, AUTOMATION or TRANSPORT idea (cables, rails, conveyors, autopilot) | [`docs/PUZZLES.md`](docs/PUZZLES.md) § THE THESIS (`@X351`) |
| Design where WAVES eventually come from | [`docs/ROBOT_ECONOMY.md`](docs/ROBOT_ECONOMY.md) |
| Add a RESOURCE, a node or a route to the economy | [`docs/ROBOT_ECONOMY.md`](docs/ROBOT_ECONOMY.md) § The spreadsheet test |
| Add a FACTION, or a relation between factions | [`docs/ROBOT_ECONOMY.md`](docs/ROBOT_ECONOMY.md) § The capstone |
| Design STATION POLITICS, or judge a social/alliance feature | [`docs/ROBOT_ECONOMY.md`](docs/ROBOT_ECONOMY.md) § The capstone |
| Price a piece of KNOWLEDGE, or add a station investment | [`docs/ROBOT_ECONOMY.md`](docs/ROBOT_ECONOMY.md) § The capstone |
| Ask what WINNING means, or add a rank, score or leaderboard | [`docs/ROBOT_ECONOMY.md`](docs/ROBOT_ECONOMY.md) § The capstone |
| SELL salvage, price something, or design a market | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2i |
| Judge a TRADER, merchant or economy-role idea | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2i |
| Change the ROSTER between missions, or design the station office | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2i |
| Judge a KNOWLEDGE, lore-unlock or discovery idea | [`docs/SETTING.md`](docs/SETTING.md) § The knowledge tree |
| Ask why the player must be physically present, or why there is no remote control | [`docs/SETTING.md`](docs/SETTING.md) § The recruitment |
| Ask why machines DECAY, or why the map is littered with wrecks nobody killed | [`docs/SETTING.md`](docs/SETTING.md) § The pollen |

### Multiplayer and the shared world — ⚠ a DESTINATION, not a queue

| Goal | Start here |
|---|---|
| Ask whether MULTIPLAYER is next, or why § 20 is so long | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Ask when NETCODE gets built, or how multiplayer is ordered | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Design MULTIPLAYER, or ask what may pass between players | [`docs/PROGRESSION.md`](docs/PROGRESSION.md) § P2i |
| Ask whether CREW may be traded, or what identity a crew member has | `tests/d4_the_person.loft` (`@X290`, `@M067`) |
| Design PvP, a raid, or co-op between players | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Ask whether a player may HACK another player's tower | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Design a TERRITORIAL or conquest mode, or ask how a leader is kept in check | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Design an ALLIANCE, betrayal or diplomacy mechanic | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Design a WORLD EVENT, or gate content on player history | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Generate TERRAIN, or pick a seed for anything procedural | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Ask what a player LEAVES BEHIND on a planet, or design persistent world content | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Ask how the shared world is HOSTED, or what carries between servers | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Ask whether the shared world CONVERGES, or add something exhaustible | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Ask what happens when players are at DIFFERENT campaign stages | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Judge a feature by WHICH PLAYERS it serves | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |
| Ask whether a campaign feature should allow for MULTIPLAYER | [`docs/DESIGN.md`](docs/DESIGN.md) § 20 |

### Picking work, and running a plan

| Goal | Start here |
|---|---|
| Pick something CONCRETE to build | [`plans/BACKLOG.md`](plans/BACKLOG.md) |
| Pick next work to do | [`plans/ROADMAP.md`](plans/ROADMAP.md) § The critical path |
| Ask what the BIGGEST missing mechanic is | ⚠⚠ **It is no longer a MECHANIC** |
| Continue plan 01 work | [`plans/01-ground-editor/README.md`](plans/01-ground-editor/README.md) § Implementation status |
| TUNE a number | `examples/numbers.json` |
| Document a new public function, or point at a test as its EXAMPLE | [`docs/EXAMPLES.md`](docs/EXAMPLES.md) |
| Look up what a `src/` file owns before editing it | [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) |
| File an outbound loft request | [QUESTIONS_FOR_LOFT.md](QUESTIONS_FOR_LOFT.md) |
| File a dryopea-internal bug | [PROBLEMS.md](PROBLEMS.md) (`@D<NNN>`) |
| Write/edit a `.loft` file | § Important conventions + loft's own `loft-write` skill |
| Run the editor | `make play` (⚠ not `loft src/main.loft`) |

### Playing it, and the three gates

| Goal | Start here |
|---|---|
| Ask what a KEY does, or what the game can do today | [`docs/PLAYING.md`](docs/PLAYING.md) |
| Change how much world the frame shows, or add anything that draws, measures or inverts a click | `src/editor_view.loft::view_ppm` |
| Play the game in a window | `make play SCRIPT=<name>` |
| Play one of the AUTHORED maps, or add one | [`maps/README.md`](maps/README.md) |
| Ask whether a map is big enough to build a base IN, or add ROOM | `maps/the_flats_04` + `@X362` |
| Validate the GAME (not a function) | `scripts/validate.sh`, then [`plans/08-game-validation/README.md`](plans/08-game-validation/README.md) |
| Add a script to the gate | drop a `.keys` in `tests/scripts/` |
| Add a validation scenario | a `.keys` + one test in `tests/08_v3_scenarios.loft` |
| Add a regression test | `tests/01_*.loft` for patterns; `golden.loft::assert_golden` for images |
| Script a run of the editor | `tests/scripts/*.keys`; `script.loft::script_run_file`; `snap <name>` |
| Gate anything that is DRAWN by GL | `scripts/validate_gl.sh` over `src/gl_gate.loft`, [`docs/RENDERER.md`](docs/RENDERER.md) § R4 |
| Add a GL fixture, or ask why `other == 0` is a legal thing to ask | `tests/gl/*.keys` + a case in `src/gl_gate.loft` |
| Ask what makes the GL gate's claim TOTAL rather than a share | `src/gl_gate.loft::gl_entity_pixels` |
| Check a change did not cost anything | `tests/11_f8_the_tick_budget.loft` |
| Find out what the SUITE spends its time on, or optimise anything | [`docs/PROFILING.md`](docs/PROFILING.md) |
| Speed up frame measurement further | ⚠ it is no longer where the time goes |
| Make the SIMULATION cheaper | [`plans/22`](plans/22-the-field-cache/README.md) |
| Judge a simulation-LOD idea (coarser away from the player) | [`plans/22`](plans/22-the-field-cache/README.md) § What this plan does NOT build |

### Capturing, authoring and replaying a situation

| Goal | Start here |
|---|---|
| Turn a state you REACHED into a test | [`plans/18`](plans/18-scenario-capture/README.md) |
| Write a situation down as a `.keys` file | `src/emit.loft::emit_keys` |
| Cut a captured situation down to the interesting part | `src/emit.loft::crop_keys` + `crop_fault` |
| Cut a fixture down to what a behaviour needs | `src/reduce.loft::reduce_keys` |
| Ask whether two runs are in the same STATE | `src/compare.loft::state_diff` |
| Author any part of a `WaveState` in a `.keys` file | `src/script.loft::script_author` |
| Author ONE enemy in a `.keys` file | `place <q> <r> <class> [heading]`, plus `stand` / `banked` / `dead` / `hit` |
| Author what a WAVE IS MADE OF | `schedule` then `compose` |
| Add a `.keys` verb that takes a hex | `src/script.loft` **and** a row in `convert.loft::keys_schemas` |
| Author a PLACE, a route or a mob in a `.keys` file | `src/script.loft` § THE PLACES + `@X345` |
| Write a mob's `slip` down, or convert one to seconds | `src/errand.loft::slip_units` / `slip_seconds` (`@D009`) |
| Save something that outlives the process, or ask what a PLANET is | `src/persist.loft` |

### The simulation — movement, waves, combat, the clock

| Goal | Start here |
|---|---|
| Change how enemies move | [`docs/ENEMY_MOVEMENT.md`](docs/ENEMY_MOVEMENT.md); [`plans/11`](plans/11-flow-field/README.md) is what it cost |
| Step a hex coordinate | `lattice.loft::lat_neighbour` |
| Tell GEOMETRY from LABEL SPACE (any coordinate change) | ask what the site depends on; plan 09 is the worked example |
| Ask whether an enemy may MOVE somewhere | `src/passable.loft::can_step` (an EDGE) |
| Ask whether an enemy may BE somewhere | `src/passable.loft::can_occupy` (a POSITION) |
| Give a mover a climb that changes while it lives | `src/passable.loft::can_climb` |
| Ask what a hex's SURFACE is (vs what is painted on it) | `src/passable.loft::hex_ground`; `hex_surface_index` for the palette index |
| Raise a hex at runtime (bodies, broken walls) | `src/height.loft` |
| Dig a MOAT, or ask what water's `drop` is for | `src/moat.loft` |
| Ask what a besieger does at a trench, or why a moat is not permanent | `src/moat.loft` § What a besieger shovels |
| Add an obstacle a wave should be able to REMOVE | `src/flow.loft::sweep_ground` |
| Ask why the crew cannot dig spoil back out | `src/vehicle.loft` § SPOIL IS NOT SALVAGE |
| Ask whether the player or the crew can cross water | ⚠⚠ **Yes** |
| Ask whether a hex is free of enemies | `src/occupancy.loft` |
| Ask who on the PLAYER's side is standing on a hex | `src/occupancy.loft::blocker_at` |
| Ask what STARTS the wave list | `src/spawn.loft::wave_provoke_step` |
| Ask why a fresh wave is not moving | `src/spawn.loft::enemy_standing` |
| Ask how far an enemy moves in a tick, or make a class FASTER | `src/spawn.loft::enemy_speed` then `enemy_bank` |
| Ask what a blocked enemy attacks | `src/spawn.loft::enemy_target` over `flow.loft::flow_desire` |
| Hurt or kill an enemy | `src/spawn.loft::enemy_hurt`; `wave_deaths` is the ONE death path |
| Judge what a wave's COMPOSITION is worth | [`plans/24`](plans/24-the-siege-front/README.md) § W2 |
| Materialise a POI's mobs, or ask what the TICK costs for a distant one | `src/poi.loft::poi_step` + `@X344` |
| Ask why the materialiser is not inside `wave_tick` | `src/play.loft::play_one_tick` |
| Cache anything for a whole sortie | ⚠⚠ **integers only** (`@X344`) |
| Ask what a mob nobody can see COSTS, or propose remembering more about one | `src/poi.loft` § WHAT AN UN-MATERIALISED MOB IS + `@X343` |
| Give a mob a body, or take one away | `src/poi.loft::poi_materialise` / `poi_release` |
| Cull, evaluate or materialise a population | `src/poi.loft::poi_survey` |
| Bound a POI's population, or ask *could this ever be in this window?* | `src/poi.loft` + `@X342` |
| Add a POI, attach a population, or ask what a POI IS to its mobs | `src/poi.loft` § ANCHORS DERIVE FROM THE POI |
| Ask how many mobs a bound costs, or propose a bound per mob | ⚠⚠ **The population is a set of ROUTES and never a list of BODIES** |
| Ask whether the BOUND is worth anything yet | `@M079` |
| Change a POI's state, or ask why one is never removed | `src/poi.loft::poi_state_set` |
| Add ambient life, or ask why a robot walks past instead of at you | `src/errand.loft` |
| Draw a mob OFF its route, or add a thing that distracts one | `src/errand.loft` § THE LURE + `@X346` |
| Make a mob CARRY something it found, or ask why a theft does not flip the bag | `src/errand.loft::errand_lure_take` / `errand_lure_drop` |
| Ask what happens to the player's salvage when a robot takes it | `@M084` |
| Add a mob ROLE, or ask where a robot on a routine is going | `src/errand.loft` § THE ROUTINE + `@X333` |
| Ask where a mob is at an arbitrary MOMENT, or add a leg to a cycle | `src/errand.loft` § THE CYCLE + `@X335` |
| Move a mob on a routine, or ask what `slip` pays for | `src/errand.loft` § THE MOVER + `@X336`, `@X337` |
| Give a round an ending it does not pass, or ask what `harvest` is | `src/errand.loft` § THE TERMINAL LEG + `@X341`, `@M078` |
| End a mob's round, or ask where a robot goes when it is finished | `src/errand.loft` § HOME IS A PLACE + `@X338`, `@M076` |
| Give a mob a JOB, a route, a home or a reason to leave one | [`docs/ERRANDS.md`](docs/ERRANDS.md) |
| Simplify, drop or defer a piece of the worldgen / errand design | ⚠⚠ **READ `@X324` FIRST** ([`docs/WORLDGEN.md`](docs/WORLDGEN.md) § WHY IT IS AN OLD DESIGN) |
| Judge ANY worldgen or terrain-derivation idea | ⚠⚠ **THE TEST** ([`docs/WORLDGEN.md`](docs/WORLDGEN.md) § THE THESIS, `@X323`): *express detail from a very compact BASE SET* |
| Judge ANY mob-behaviour idea | [`docs/ERRANDS.md`](docs/ERRANDS.md) § WHY (`@X303`) |
| Add a POINT OF INTEREST to a scenario | [`docs/ERRANDS.md`](docs/ERRANDS.md) § FEW, AND EACH ONE LOAD-BEARING (`@X305`) |
| Ask what happens to a POI the player destroyed | [`docs/ERRANDS.md`](docs/ERRANDS.md) (`@X304`) |
| Ask why an off-screen mob is not simulated, or propose simulation LOD | [`docs/ERRANDS.md`](docs/ERRANDS.md) § The scenario GROWS (`@X299`) |
| Ask how big the world behind a scenario is | [`docs/ERRANDS.md`](docs/ERRANDS.md) § The two scales (`@X298`) |
| Pick a LANDING SITE, or ask what makes one good | [`docs/WORLDGEN.md`](docs/WORLDGEN.md) § LAND IN THE OVERLAP (`@X317`) |
| Decide whether new worldgen/mob code is a LIBRARY or dryopea's | [`docs/WORLDGEN.md`](docs/WORLDGEN.md) § THIS IS LIBRARY WORK (`@X322`) |
| Compose block detail with coarse heights, or ask why shapes look pasted on | [`docs/WORLDGEN.md`](docs/WORLDGEN.md) (`@X321`) |
| Ask how many block VARIANTS a case needs, or why terrain looks tiled | [`docs/WORLDGEN.md`](docs/WORLDGEN.md) (`@X319`, `@X320`) |
| Author a BLOCK, or ask what a coarse cell admits | [`docs/WORLDGEN.md`](docs/WORLDGEN.md) § THE WORKED EXAMPLE (`@X318`) |
| Derive fine terrain from a coarse cell | [`docs/WORLDGEN.md`](docs/WORLDGEN.md) § THE INHERITED SHAPE (`@X316`) |
| Ask where TREES, MINES, ROADS, RIVERS, COAST or CLIFFS come from | [`docs/WORLDGEN.md`](docs/WORLDGEN.md) § WHERE SCENARIO-SCALE DETAIL COMES FROM (`@X315`) |
| Derive a fine hex from a coarse one, or add a terrain rule | [`docs/WORLDGEN.md`](docs/WORLDGEN.md) (`@X313`) |
| Add a DISTANT VIEW, a vista, or anything on the horizon | [`docs/WORLDGEN.md`](docs/WORLDGEN.md) § THE SECOND REASON (`@X312`) |
| Judge a DERIVATION whose accuracy you cannot gate | [`docs/WORLDGEN.md`](docs/WORLDGEN.md) (`@X311`) |
| Generate anything, pick a SEED, or design the world map | [`docs/WORLDGEN.md`](docs/WORLDGEN.md) (`@X307`-`@X312`) |
| Turn the core OFF, or ask what the jammer switch costs | `src/jammer.loft` |
| Place a TRAP, or ask why re-arming one costs a trip | `src/trap.loft` |
| Judge whether a TRENCH is worth digging | `@M059` |
| Advance the GAME | `src/play.loft` |
| Ask whether a session is LIVE, or start one | `src/play.loft::play_mode` |
| Advance the game by TIME, or change the tick's length | `fixstep::clock_advance` / `clock_step`; `TICK_STEP_UNITS` in `spawn.loft` |
| Pause, fast-forward, survive an alt-tab, or drive one clock from another | `fixstep` § THE POLICIES |
| Add a one-shot DURATION, or ask why a timer needs no epsilon | `fixstep::Timer` |
| Ask whether a mover survives a SHORTER tick, or change `TICK_SECONDS` | `tests/26_l0_the_timestep_sweep.loft` |
| Ask whether a TIMER survives a shorter tick | `tests/26_l3_the_timers.loft` |
| Ask whether the run is over | ⚠⚠ **`DESIGN.md` § 14** |
| START a base, or ask where a landing may GO | `src/landing.loft::landing_descend` + `landing_place` (`plans/32`) |
| Author a LANDING in a `.keys` file | `land <q> <r> [seed]` (`plans/32` L3) |
| Judge whether a landing SITE is a real choice | ⚠⚠ **`@M091`** |
| End a run, or ask what a sortie was WORTH | `src/scramble.loft` + [`plans/28`](plans/28-the-scramble/README.md) |

### Structures, towers, the crew and what they carry

| Goal | Start here |
|---|---|
| Build something, or ask what a build ORDER is | `src/build.loft` |
| Ask how strong a wall hex is | `src/damage.loft::structure_max_hp` |
| Ask how much a wall has left | `src/damage.loft::structure_hp` |
| Break a wall | `src/damage.loft::break_structure` |
| Judge whether a CREW MEMBER should be told what to do | `@M070` |
| Judge whether a DEFENCE is worth building | [`plans/12`](plans/12-combat-resolution/README.md) § B7 |
| Add a TOWER TYPE, or ask what an EMP / scrambler weapon does here | `DESIGN.md` § 7 § THE DISH (`@X348`) |
| Ask what the opening 200 points buys, or judge a LANDING-LOADOUT idea | `tests/d2_the_landing_choice.loft` (`@X288`, `@M065`) |
| Ask what a wall is MADE of, or why the ground matters | `src/damage.loft` § Footing (`@X284`) |
| Ask whether a tower can HIT something | `src/tower.loft::tower_sees` |
| Ask why a tower is not shooting | `src/tower.loft::tower_sight_fault`; `tower_black` is the other answer |
| Bring a spent tower back | `src/tower.loft::tower_repair_tick` |
| Take a tower's top off, move it, or evacuate it | `src/spawn.loft::wave_take` / `wave_drop` |
| Judge whether a TRANSPLANT is worth doing | [`plans/17`](plans/17-tower-hot-swap/README.md) § T3 |
| Run the suite without sitting and watching it | `scripts/gate.sh start` then `wait` in the BACKGROUND |
| Find out why a base cannot be played to its end | [`plans/16`](plans/16-the-wave-system/README.md) § W4 |
| Bring a lost crew member back | `src/spawn.loft::wave_drop` at the core |
| Take a crew member out of the run | `src/helper.loft::helper_wreck` |
| Judge whether fetching a lost crew member is worth it | [`plans/17`](plans/17-tower-hot-swap/README.md) § T3 |
| Judge what another CREW MEMBER is worth | [`plans/14`](plans/14-helpers/README.md) § Status |
| Add a crew SKILL, or ask what a detection radius detects | `src/skill.loft` |
| Ask why a crew member is slow, or add something that TIRES them | `src/endure.loft` |
| Pick something up, carry it, put it down | `src/carry.loft` |
| Add a new kind of carryable thing | a `CARGO_*` constant + a destination rule |
| Add a value to a closed set a `.keys` file can carry | ⚠⚠ **the WRITER and the READER are a PAIR** (`@D007`) |
| Add a FIELD to `WaveState`, or ask what a new one owes | ⚠⚠ **three sites and a `.keys` verb**: `wave_state_empty`, `emit.loft::crop_state` (run-wide switches are carried WHOLE), and a `compare.loft::state_diff` row |
| Clear rubble / collect after a tower | `src/vehicle.loft::salvage_at` |
| Place or restore a marker of any kind | `src/markers.loft::place_marker` |
| Add a marker kind | append a constant, bump `MARKER_KIND_COUNT`, add rows |
| Change what a key does | `src/bindings.loft::editor_actions` |
| Add a PLAY action (a key that drives the game) | a row in `editor_actions` + a field on `EditorInput` + `play.loft::play_actions` |
| Ask why WASD does two different things | `src/bindings.loft::editor_input_from` |

### Drawing it — the camera, the mesh, the roster

| Goal | Start here |
|---|---|
| Change what a frame contains | `editor_view.loft::render_editor_frame` |
| Draw the game in the WINDOW, or ask what a play frame costs | `src/play_view.loft` |
| Ask how the renderer knows the TERRAIN moved | `src/play_view.loft::mesh_watch_dirty` |
| Add a GL draw call, or ask why the window goes BLACK after pressing P twice | the GL STATE |
| Ask where the game's CAMERA lives, or why the editor's view is a mode of it | `src/render_camera.loft`, [`docs/RENDERER.md`](docs/RENDERER.md) § R1 |
| Ask where the game's camera is REMEMBERED between frames | `PlayState.cam` |
| Ask why the camera eases, or add a valve to it | [`docs/RENDERER.md`](docs/RENDERER.md) § R2b |
| Ask what shortens the camera's boom, or add an occluder | `render_camera.loft::camera_boom_free` over `passable.loft::sight_first_block` |
| Point the camera at the vehicle, or ask which way it is facing | `render_camera.loft::camera_follow_vehicle` |
| Put a hex into the CAMERA's world, or ask which way is up in 3-D | `render_camera.loft::lat_to_world` |
| Ask what a frame draws BETWEEN two ticks, or why there is no interpolation | `fixstep::clock_alpha` / `play.loft::play_alpha` |
| Draw the GROUND, or ask why the terrain mesh does not blend | [`plans/25`](plans/25-the-terrain-mesh/README.md) § What was measured first |
| Add a face to the mesh, or ask why a wall's side is drawn once | `ground_mesh.loft::ground_side_faces`, [`plans/25`](plans/25-the-terrain-mesh/README.md) § M1 |
| Mesh a TILE, or ask which tiles an edit invalidates | `ground_mesh.loft::ground_chunk_mesh` over `src/mesh_chunks.loft` |
| Ask what draws SEA, or why the mesh is wider than the paint | `mesh_chunks.loft::mesh_hex_drawn` |
| Ask what a mesh EDIT costs, or wire the GL path into play mode | [`plans/25`](plans/25-the-terrain-mesh/README.md) § M4 |
| Ask why the ground tile is 8x8 | `@X096` + `@M041` |
| Compare two builds of one mesh | `src/mesh_crc.loft::mesh_crc` |
| Ask what an entity IS, or add a socket to one | `src/part.loft`, [`docs/PARTS.md`](docs/PARTS.md) § D3 |
| Draw an ENTITY, or change what one looks like | [`docs/PARTS.md`](docs/PARTS.md) |
| Draw the ROSTER, or ask why an entity is not in the frame | `src/entity_view.loft` |
| Draw a thing lying on the GROUND, or ask why a beacon you set down is invisible | ⚠⚠ **It is not any more** |
| Ask which POSE an entity is drawn in, or add a joint the simulation drives | `src/pose.loft` |
| Ask what a tower's top is, in the art | [`docs/PARTS.md`](docs/PARTS.md) § D3 |
| Turn an entity to face somewhere | `part_mesh.loft::part_emit_facing` |
| Ask why an entity draws NOTHING while every count looks right | the WINDING |
| Pick a colour for anything that is DRAWN | `entity_view.loft::entity_colour` |
| Pick a colour for anything DRAWN OVER the world, or add a colour RAMP | `@X098` |
| Draw TEXT anywhere in dryopea | `src/font.loft` |
| Ask whether a CREW REMARK, the debrief or the lore delivery is still blocked | ⚠ **no** |
| Understand library extraction | § Loft consumer relationship |

## Branch policy

### Current phase — pre-game-shippable: commit + push directly to `main`

**Until a runnable game build exists, direct commits to `main`
are the normal flow.**  The repo is small, single-author, and
the cost of branching ceremony outweighs its benefit while the
foundation is being laid.

⚠⚠ **ALWAYS PUSH AFTER COMMITTING — the user's standing instruction, and
it is a SAFETY measure** (*"always push as a safety measure"*, restated
2026-08-26).  The remote is the **backup of record**, and work that
exists only in a local commit is work that can be lost.  ⚠ This line
previously said *"push when the user asks — no automatic pushes"*, which
was stale from the day the instruction was given.

⚠ **The override is about PUSHING only.**  Still never create a branch or
open a PR unprompted — that ceremony is unchanged by this.

**Trigger for switching to the formal flow below:** the moment
there's a runnable game — even a minimum-playable validation —
this section is retired and the **MANDATORY** rules below
become the policy.

### Future phase — once a runnable game exists — MANDATORY

**Direct commits to `main` will not be allowed.**

All changes — features, design updates, plan edits — must land
on a feature branch and reach `main` only through a pull
request.  CI gates each PR.  `main` becomes the release branch.

#### Rules (active once the policy switches)

1. **Never `git commit` directly on `main`.**  If you accidentally
   land on `main`, move the change to a feature branch before
   anything else.
2. **Pushing commits is OK by default — unless there's an open PR
   on the branch that the push would disturb.**  For a long-lived
   working branch with no open PR, push freely after each green
   commit.  When the branch has an open PR, do NOT push without
   an explicit user instruction.
3. **Never create a branch or open a PR unless the user
   explicitly asks.**  "Implement plan 01 phase E1" is *not* a
   PR instruction.  Only run `gh pr create` or `git checkout -b`
   after the user explicitly says "create PR", "open a PR",
   "merge", or "switch to a new branch".
4. Default branch name for general work: a GENERAL slug
   (`work`, `cleanup`, `housekeeping`).  ONLY a substantial plan
   earns a specific branch name.
5. Merging to `main` is via a GitHub pull request — not a local
   `git merge`.

## Git safety — MANDATORY

### Never use `git stash pop` or `git pull` with uncommitted changes

Both can produce unrecoverable working-directory states.  Always
commit before any operation that changes the working tree.  To
compare with main, use `git diff main -- <file>` or `git show
origin/main:<file>` — no branch switch needed.

### Never use `git bisect` or `git checkout HEAD -- <files>`

Both routinely destroy multi-session work-in-progress.  To
investigate a regression, read the relevant code paths directly
or use `git show <commit>` / `git diff <commit>^ <commit>`.

## Documentation validation

We **don't** have a loft-style `@P` tracker + `./scripts/idx`
indexer yet.  Triggers for adding one:

⚠⚠ **PARTLY BUILT 2026-08-28** (`@X325`): `scripts/tags.sh` runs inside
`scripts/test.sh` and fails on any `@X###` / `@M###` citation that does
not resolve to a row in `docs/DECISIONS.md` — **394 defined, 390 cited,
all resolve**.  ⚠ It is the *indexer* half of what this section
anticipates, and it exists because the third trigger below effectively
fired: four tags were cited from ten files (one of them `src/`) and
defined only inside a RANGE row nothing was expanding.

- First dryopea-side P-issue gets numerous enough that prose
  references stop being practical (PROBLEMS.md currently has
  one `@D` row; trigger fires somewhere around ~20).
- Documentation count crosses ~25 (**currently 27** — `docs/*.md`; it read
  "~12" until 2026-08-26 and "21" until 2026-08-27, so this trigger is
  closer than it looked and is still moving).
- A specific drift incident makes the manual scan painful.

Until then: keep cross-references prose-form (§ section names)
+ explicit relative-path markdown links.  Run `scripts/test.sh`
before committing — it's the only doc-adjacent automation we
have today (validates tests via assert_golden + the loft test
runner).
