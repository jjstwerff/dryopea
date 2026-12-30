<!--
Copyright (c) 2026 Jurjen Stellingwerff
SPDX-License-Identifier: LGPL-3.0-or-later
-->

# 35 — The alpine world, and the hoverbike in it

**Value:** `G` · **Effort:** `VH`

## Status

**OPEN — W0 and W0b done 2026-12-27 (`@M099`, `@M100`), and the first triangle
set is in [`triangles/`](../../triangles/README.md).  W1 is done too: a hex of land has a
height of its own, and so are W2 and W5: `make play WORLD=1`
is a seeded world to ride through.  Since 2026-12-28 `terrain_world` makes it (A2, `@X386`).  W4 draws its ground as slopes.  Cliffs and
stone glides are in too (W3a, `@X387`), as straight walls (`@X389`).  The vehicle is
the hoverbike of tile-world-game (V1 to V3, `@X388`).**

### Handoff, 2026-12-27

**`make play WORLD=1`** opens a seeded 3-D world to ride through: W/S drive, A/D
turn, Shift boosts, Esc leaves.  Any whole number is a world.

| Piece | File |
|---|---|
| Land height per hex (W1) | `src/painted.loft` § `level_set`, read by `passable.loft::hex_height` |
| The seeded world and its tiles (W2, W5, L2) | `src/land.loft`, held in `src/painted.loft` § A seeded world has LAND under the paint |
| Smooth riding: a place and a heading of its own, moved by `hex_walk` (L4) | `src/ride.loft` |
| Sun, haze, far land, sea | `src/land_view.loft` |
| Slopes and faces (W4) | `src/ground_mesh.loft` § `corner_height` |

Seen working: rides of 15 s through six seeds, from a test driver under a software
display.  The game window itself opens on world 1 and draws it: 98 s to compile the first
time, 3 s after that.  `tests/35_w5_the_ride.loft` passes.  W1's full run had two
failures, both counts of verbs or scenarios, updated since.  On `f848776` all three
gates are green: 1871 tests, 79 scenarios, 3 GL fixtures.  **Not verified yet**:
how the ride FEELS under a hand; since 2026-12-30 it is moved by forces (§ The ride has weight).

Next, in order: the library additions U1 to U5 and with them L3 and L5 (§ The land on the
libraries); the placing of the triangles in `hex_terrain`
(P1 to P4, § Placing the triangles); W3 (steep slopes as cliff faces); then B1, which must also write what was built to
disk: it stays while the game runs and is not read back when a world is opened again.

⚠ `LOFT_PER_FILE=0` is set in the Makefile and both validate scripts because of
[loft#3233](https://github.com/loft-lang/loft/issues/3233).

## Goal

A base is landed on a seeded world of oceans, hills and mountains shaped like
the Ortler, with the great trees lying across it, drawn as real relief by the
current `hex_*` libraries, and driven over in the hoverbike.

## What the owner asked  (2026-12-27)

1. The world is drawn with the latest hex libraries.
2. Hills come from crawler's definition: the real Alps round the Ortler, with
   a **seeded random** making the hills, mountains and oceans (`@X363`).
3. Crawler's **triangular biomes**, placed on the world hexes: river land, ice,
   mountain meadow, cliff sides with stone rushes, hill sides.
4. **A steep slope becomes cliff faces, not a flat tilted surface, and the
   biomes include triangles that hold those faces** (`@X364`).
5. **It is an alien world: some triangles hold the great trees, whose trunks
   grow horizontally** (`@X366`).
6. **The triangles can be edited later**, so they are a set of files, each piece
   **turned** onto the map: fewer to draw, and room for variants (`@X367`).
7. **Some biomes win from others and creep into them** — rivers with their curves,
   mountains and lakes into lowlands — so no triangle's straight side shows
   (`@X368`).
8. The main vehicle is the one in tile-world-game's house review: the
   quadcopter with a seat (`@X365`).  Not `parts/vehicle_body.hxw`, which is a
   1930s touring car.

## Anchors

- [`docs/WORLDGEN.md`](../../docs/WORLDGEN.md) — the design this builds:
  `@X313` (six neighbours), `@X316` (blocks), `@X320` (edges), `@X321`
  (residuals), `@X311` (talus).
- [`docs/DESIGN.md`](../../docs/DESIGN.md) § Trees as terrain and
  [`docs/SETTING.md`](../../docs/SETTING.md) § What a tree IS — the trees.
- [`docs/PARTS.md`](../../docs/PARTS.md) § D7 — the vehicle, whose shape V1-V3 replace.
- `../crawler`: `OVERLAND.md` § 12b-12e, `src/overland.loft`, `src/talus.loft`.
- `../tile-world-game`, branch `house-review-join`: `VEHICLE.md`,
  `vehicle.loft`, `levels/houses/vehicle.json`.  ⚠ Not on that repo's `main`.
- Here: `src/passable.loft`, `src/height.loft`, `src/ground_mesh.loft`,
  `src/entity_view.loft`, `src/pose.loft`, `src/landing.loft`.

## What exists, and what does not

| | state |
|---|---|
| Coarse terrain, pit fill, flow, rivers | ✅ `hex_terrain` 0.1.9 |
| Ground with a height per cell, shared corner heights, normals, cliffs | ✅ `hex_ground` 0.1.8 |
| The Ortler's heights and landcover bands | ✅ crawler, 80 × 80 cells |
| Shared corner / side / centre ownership ("contracts") | ✅ crawler `overland.loft` |
| Talus: rubble at the foot of a face | ✅ crawler `talus.loft` |
| **A catalogue of triangle biomes** | ✅ first set in `triangles/`, read only by the probe.  crawler has the design and a Python blueprint; its loft code samples per point and has no triangle blocks |
| **A ground height in dryopea** | ❌ height comes from the palette kind plus rubble |
| The hoverbike as data, with its builder | ✅ but in a game's file on an unmerged branch, not in a library |

## W0 — what the probe measured  `@M099`

[`probe/w0`](../../probe/w0/) builds a 40 × 40 world of 1.5 km cells on
`hex_terrain`: seeded noise, ranked, and mapped so the lowest 35 % is ocean, the
next 30 % lowland, and the top 35 % follows the Ortler's own height curve.

![Two seeds: the ground, and the triangle biomes; dark red triangles hold cliff faces](../../probe/w0/worlds.png)

- **The premise holds on all six seeds**: 27-31 % ocean, 7-13 % coast, 6-9 %
  river land, 1-2 % ice, 5-7 % meadow, 33-36 % hill side, peaks at 3897 m.
- **Tilted slopes cannot be driven.**  31-59 % of hex steps on land rise more
  than the vehicle's 0.4 m climb, 10-34 % more than a robot's 2.0 m.  0.4 m a
  hex is a 17° slope.  This is what `@X364` answers.
- **Faces belong to every biome, not to altitude.**  A third to a half of the
  hill-side triangles are steeper than 17°, 13-32 % of the river ones, 10-21 %
  of the meadows and 18-55 % of the ice.
- **The scale decides whether a map holds a landscape.**  A 65-hex map sees
  1.04-1.17 biomes at 1.5 m a hex and 1.66-1.77 at crawler's 15 m.

⚠ **What it does not show**: the relief amplitudes are the probe's own guesses,
and the ground is noisier than the Alps.  No cliff face has been built yet; only
which triangles need one is known.

## W0b — the set, turned and contested  `@M100`

![Left: straight triangles. Right: contested biomes, with cliffs, their ways up (yellow) and trunks](../../probe/w0/borders.png)

- **The set is three files**: 9 biomes, 8 cliff layouts, 5 trunk layouts.  Turning
  brings the trunk crossings that must be drawn from seven to three; cliffs need
  four, because `AC` is always the steepest side.
- **Borders leave the triangles**: half of a contested border lies more than
  190-250 m from any straight one, on sides of 1500 m.  16-22 % of the land changed
  hands.
- **Creeping alone was not enough.**  The first version moved borders so little that
  the triangles still showed.  The place itself is now swirled as well, and a
  river's land follows the river's own course.
- **Both sides of a border agree by construction**: the winner is read from the
  point on the map alone, never from the triangle being laid.
- A broken set is refused by name: equal ranks, a ground the palette lacks, a cliff
  with no way up, a point outside the triangle.

⚠ The contest decides the **cover**, not the **height**.  Height is continuous
already; how rough the ground is must be blended across a border by W3.  Ways and
trunks are still drawn as straight pieces between their points; W3 curves them.

## The cliff rule  `@X364`

A triangle's three centres fix its total drop, `D`.  Walkable ground keeps a
gentle grade `g`, below the vehicle's 0.4 m a hex; whatever `g` cannot carry goes
into faces:

> `D  =  (run × g)  +  (sum of the face heights)`

So the coarse height is kept exactly, and the steepness is in few hexes rather
than all of them.  At a face's foot lies the stone rush: crawler's talus, at its
35° rest angle.

~~Every faced triangle therefore needs a way up.~~  Withdrawn by the owner, 2026-12-28
(`@X387`): much of the land may be out of reach.  Natural land nearly always has a way
round, and players can build or dig one.

**Neighbours must agree on a shared side.**  Steepness is owned by the hex
centre and blended across the triangle, like the height, so the two sides of a
border compute the same faces (`@X320`).

## Cliffs and stone glides  `@X387`

The owner, 2026-12-28: a variety of cliffs that follows from the land about them, not a
solid wall round a mountain, with stone glides under and between them.

![Cliffs from the seat, worlds 1, 1, 3 and 4](../../probe/w0/cliffs.png)

`hex_terrain::terrain_crag_at` answers what one point of steep land really looks like, from
its height and the lie of the land about it.  Its ten numbers are `triangles/cliffs.json`.

- **Where**: spurs and the steepest sides stand bare, hollows fill with stone, and a noise
  as broad as a crag begins and ends each one.  Chutes of stone run downhill between them.
- **What**: layers of uneven height, a little tilted and bent.  Each is a ledge, stone at
  its back, then an upright face.  Together they climb what the slope climbed, so the
  mountain keeps its height and shape.
- **Gentle land is not touched**, nor the last 25 m beside a river.
- **Stone is drawn as a slope though no vehicle climbs it**: its colour says so.  A hex that
  is built on, dug or piled up goes back to upright sides.

**What was tried first and dropped.**  Layers over all steep land gave clean cliffs that ran
round every mountain as rings; `probe/w0` keeps no picture of it.  One or two lines a
triangle, as `faces.json` draws them, cannot do it alone: a steep triangle climbs 50 m and
more over 130 m, so each line would be one wall of tens of metres.

⚠ `faces.json` is still read by the probe only.  With P2 its lines can say where the great
walls of a triangle run; the crags then lie between them.
The middle distance, to about 200 m, has the crags in its shape, a sample every other hex;
beyond that there are only stone colours.
⚠ High ground is hardly reached by driving, as before (`@M117`): it waits for building.

### Cliffs as straight walls  `@X389`

The faces stood on the hexes' own sides, so a cliff was a row of flutes.  `src/cliff.loft`
follows each chain of cliff edges and cuts it into runs along `hex_shape`'s **24 wall
directions**: a run goes on for as long as its edges could be one straight wall, which is
within the zigzag the grid makes of a wall in that direction (0.375, 0.65 or 1.144 m wide).
The corners move onto the run, and the hexes on both sides draw them there, so nothing opens.

- Only the drawing and the ground under a rider move.  Which hex is high, how high, and what
  may cross are as they were.
- A hex that was built on keeps its shape, and so do the corners it shares.
- A chain is cut where it crosses to another tile of land, so a tile can be made alone.  ⚠ A
  cliff that runs north along the very border of two tiles is smoothed but not straight.
- ⚠ The run cutting belongs in `hex_shape`: `wall_read_run` reads one exact run, and
  `hex_draw::cells_outlines` closed outlines in 12 directions.

Checked by `tests/35_w3_the_straight_cliffs.loft`: a straight cut in each of the 24
directions comes out as that wall, whichever tile is made first.

## The land is made by water and ice, not by noise  `@X379`

The owner, 2026-12-28: the mountains are too high because too many mountain tiles add up;
compare with the original Ortler map.  Streams must make valleys that have terrain of their
own.  And the real Alps are mostly not random: ice-age glaciers made the big valleys.
Compared with crawler's 80 x 80 cells of the real map (`@M110`):

**1. Too high: detail that adds up.**  The number of high cells and their heights are right.
The ridge detail laid over them is not.  It takes a cell's steepest drop, adds a fifth for
each steep neighbour, and only ever adds height:

| Height over what the cells say (m), in mountains | half under | nine in ten under | 99 in 100 under | Highest point, four seeds |
|---|---|---|---|---|
| The real map | 0 | 174 | 330 | 3932 |
| The game | 559 to 763 | 2156 to 2729 | 3381 to 4607 | 5968 to 8458 |
| Neighbours no longer add | 211 to 294 | 781 to 957 | 1226 to 1588 | 3480 to 4764 |
| And a fifth of the rise: **proposed** | 45 to 61 | 155 to 193 | 247 to 321 | 3004 to 3979 |

crawler met the same fault on this map (its `gap-analysis.md`, F3) and switched the detail off.

![30 km each.  Left: the real map.  Middle: the game.  Right: the detail put right, which leaves a dome](../../probe/w0/ortler.png)

**2. That leaves domes, because the valleys are missing.**  Of the cells over 1500 m:

| | Valleys | Ridges | Drop to the steepest neighbour: median, 99 in 100 under |
|---|---|---|---|
| The real map | 21 % | 28 % | 572, 1038 m |
| The game | 2 % | 9 % | 477, 1238 m |
| Streams cut the land, world as large as now | 10 % | 29 % | 630, 1354 m |
| The same, 120 km wide | 13 % | 26 % | 517, 1151 m |

Land is lifted where the seed says, water runs off it, and streams wear it down by how much
they carry (`streams.py`).  Valleys then branch and join.  A second noise gave ridges, but
steps too steep.

**3. The world is too small.**  It is 60 km wide, as the real map is; but that is mountain all
over, and ours also holds a sea, a lowland and the whole height range.  **120 km is proposed.**

**4. Ice made the great valleys, and its mark is inside the cell.**  Height over the valley
floor, going sideways from its line, on the real map's finer mesh:

| | 0-700 m | to 1400 | to 2100 | to 2800 | to 4200 |
|---|---|---|---|---|---|
| Great valleys (over 100 cells drain through) | 51 | 207 | 539 | 734 | 1102 |
| Small valleys (4 to 20 cells) | 132 | 289 | 505 | 539 | 515 |

A great valley is a trough: a floor some 2 km wide and nearly level, then a wall.  A small one
is a notch.  Also ice's: a side valley drops 336 m at its mouth, against 225 m where only streams
cut.  Ice added to the coarse map (`ice.py`) brought 267 m and valleys 2.1 cells wide (real:
1.8), but laid their floors at sea level, so over all marks it was no better: 0.19 off against
0.20.  So the coarse map takes streams, and only **counts** the ice that passed.  That number
shapes the valley between the cells: flat floor and steep wall where much passed, a notch where
none did, a step with a waterfall where a side valley hangs, a lake where the floor was dug deep.

![80 x 80 cells each.  Left: the real map.  Middle: streams.  Right: streams, then ice.  Colours are dealt from the real map's own table](../../probe/w0/ice.png)

**5. The land once stood higher than its mountains do now**  (`@X380`).  The owner, 2026-12-28:
tectonics raised whole landscapes, and water and ice cut into them; we work back from what is
left, so the highest point there ever was is above today's peaks.  Two measurements, `uplift.py`
(`@M111`):

- **The real map, filled again.**  A surface laid over crests 3 to 6 km apart averages 2630 to
  2860 m, against 1995 m today: 24 to 30 % is gone.  This is a floor: the crests wore down too.
- **Forwards.**  Lift a whole landscape evenly but for a broad swell, let streams cut, and give it
  no heights.  With the lift set so that the average is right, 27 % wears away, the land was raised
  to 3919 m where 3179 m is now the highest, and the very highest peak lost 563 m.

So today's peaks must not be the ceiling of the lift.  ⚠ But forwards alone does not give the
Ortler yet: at the right average its peaks are 750 m too low and its valleys 300 m too high.
Rock that wears unevenly, and crests that rise as the valleys beside them are emptied, are the
likely causes; neither was tried.  Until then **lift and wear decide the shape, and the Ortler's
curve, stretched to the world's own top (6), deals the heights last, by rank**.  That keeps every slope's direction, so water still runs down.

**6. High peaks are rare and far apart**  (`@X381`).  The owner, 2026-12-28: the Alps peak higher
than the Ortler, but not everywhere, and the real high peaks can be far apart.  Dealing every
world the Ortler's own curve gave each the same top, 3897 m, which is wrong.  From the highest
summit of eleven groups (`peaks.py`, `@M112`):

| | Highest | To the nearest higher one |
|---|---|---|
| Mont Blanc | 4806 m | |
| Monte Rosa, Finsteraarhorn, Ecrins, Gran Paradiso, Bernina | 4049 to 4634 m | 47 to 138 km |
| Ortler, Grossglockner | 3905, 3798 m | 51, 177 km |
| Marmolada, Zugspitze, Triglav | 2864 to 3343 m | 96 to 117 km |

So a 120 km world has room for **one high group, sometimes two**, and lower mountains round it.
Within the Ortler map itself the tops of 30 km blocks run from 2503 to 3932 m.  Two changes:

- **Each world draws its own top**, and the curve is stretched to it (range in 7).
- **The lift swells over some 60 km**, to 30 % less at its lowest.  Block tops then run from 2581
  to 3777 m, and the highest peak of eight worlds from 2910 to 4331 m.  At 45 % the low blocks
  fall to 2312 m, below the real ones.

⚠ That trial applied the swell after the streams, which can tip a level valley floor the wrong
way; it belongs in the lift, before they run, as in 7.  ⚠ Ours has 5
summits over 3000 m in a world where the all-mountain Ortler map has 36.

**7. No two worlds alike, and every one has mountains**  (`@X382`).  The owner, 2026-12-28.  Until
now each seed got exactly 35 % sea, 30 % lowland and 35 % mountain.  Now each draws its share of sea,
its share of mountain, its top (2600 to 4800 m) and how broad its ranges are (`unequal.py`, 40
worlds of 120 km, the swell in the lift; `@M113`):

| | Least | Middle | Most |
|---|---|---|---|
| Sea | 16 % | 40 % | 55 % |
| Land over 700 m | 12 % | 28 % | 51 % |
| Highest peak | 2603 m | 3781 m | 4654 m |
| Largest range over 1500 m | 567 km² | 1840 km² | 4074 km² |

Mountains are certain because the share and the top are dealt, not hoped for.  From every land
cell in all 40 water can run down to the sea or off the map; on heights thrown at random 21 % cannot.
The comparison with the Ortler holds for the high worlds only: those over 3800 m have 14 %
valleys, those under 3000 m 5 %, as gentler mountains should.

**8. Terrain goes by place, not by height alone.**  The real map, at one height:

| 2500 to 2970 m | ice | stone | meadow | | under 1000 m | water | fields | wood |
|---|---|---|---|---|---|---|---|---|
| valley | 16 % | 59 % | 20 % | | valley | 21 % | 11 % | 59 % |
| slope | 7 % | 83 % | 10 % | | slope | 7 % | 32 % | 56 % |
| ridge | 3 % | 90 % | 6 % | | ridge | 8 % | 17 % | 58 % |

The game goes by height, and differs most in two bands: from 2150 to 2500 m it has 13 to 19 %
stone where the real map has 41 %, and over 2970 m three quarters ice where it is half.

**So the seed only says where land lifts and how rough it is; the rest follows**: lift, streams,
how much ice passed, heights dealt by rank, valley shapes, terrain by height and place, then trees, places and roads.
Water and ice go into `hex_terrain`; the Ortler's curve and the table of terrain stay dryopea's.

### Continents, and the choice from orbit  `@X383`

The owner, 2026-12-28: a library routine makes these worlds, configured by call-backs into the
program; a world has different continents with different configurations, so players choose from
orbit where to land.  An Antarctica and a Greenland become possible.

Built: `terrain_world` in `hex_terrain` 0.1.11,
[loft-libs-world#90](https://github.com/loft-lang/loft-libs-world/pull/90), on top of #89.

- **A continent is a plain record**: name, kind, place, size.  dryopea keeps them in a file.
- **The kind is dryopea's own number.**  The call-backs are told it and answer with that
  continent's numbers, where its land lifts, how its mountains share out their height, a cell's
  height, its ground, and what a lake is there.
- **There is sea between two unless they are joined** (below).  Before anybody lands, each continent says how much land it
  has, its highest point and how many cells of each ground: what the orbit screen shows.

![220 x 150 cells of 1500 m: Alps, Greenland (an ice sheet inside a rim of rock), Antarctica (all ice), islands](../../probe/w0/continents.png)

#### Continents that are not apart  `@X384`

The owner, 2026-12-28: continents are not always disconnected, as in the real world.  India is a
continent of its own, and Europe is quite different from Africa.  So a border has settings too:

| Setting | From | To |
|---|---|---|
| how much of it is land | a narrow neck (Africa and Asia) | all of it (Europe and Asia) |
| how hard the two pushed | they run on level | the highest mountains of both along the border (India and Asia) |
| over what width one becomes the other | | |

- **Each side stays itself**: its own kind, grounds, lakes and line on the orbit screen.
- **The border is no cliff**: heights and the wear of streams blend over it (`@M115`).
- **There is always a way by land over a join**, so a run may walk from one continent into the next.
- **A cell near a border is told the other kind and how much of it**, so grounds thin out into one
  another instead of changing at a line.

![Four seeds of one plan, before water came first](../../probe/w0/joined.png)

A world of four continents takes one to two seconds to make, compiled (`@M114`, `@M115`).

#### Water first, then the mountains  `@X390`, `@X391`

The owner, 2026-12-28: the continents are still nearly an even field of mountains.  Real young
mountains stand mostly at fault lines, old ones are ground down to higher hills, and the
continents that already clash say where the young ones are.  Broad fields of mountains (Alps, Rockies)
exist where an area was pushed up for a long time.  And our water runs nearly always straight out from
the main ridge, which real water does not.

The base idea is the owner's: **give every hex a direction first, without looking at the
mountains; then follow the water, and where it meets itself again send it to a random point
further away.**  crawler has the other half written down, never coded (`OVERLAND.md` § 7i): water
pattern, then divides, then ranges on the divides.  Until now we did it the wrong way round.

1. **Directions.**  A random one per hex, leaning like its neighbours' over some 14 km.
2. **Circles.**  Follow the water.  A circle is opened at its hex nearest to a random point further
   away, and its water led towards that point until it meets water that is not its own.
3. **Push.**  Hardest along the borders of continents that clash; a third of that along one old seam
   inside each continent; a little everywhere.
4. **Heights.**  Each hex stands above the one its water runs to, by its push, and less where much
   water passes.  Ranges then stand on the divides by themselves.
5. **Capture.**  A hex over 500 m above a lower neighbour drains into that one instead.

![Four seeds.  Left: today.  Right: water first](../../probe/w0/water.png)

`probe/w0/water.py`, four seeds, rivers over 700 m against the way the country slopes over some 12 km (`@M119`):

| | Straight out | Askew | Along the range | Valleys | Ridges | Land over 700 m |
|---|---|---|---|---|---|---|
| The real map (all mountain) | 51 % | 31 % | 19 % | 22 % | 28 % | 93 % |
| Today's worlds | 68 % | 24 % | 8 % | 17 % | 37 % | 44 % |
| Water first | 49 % | 31 % | 20 % | 13 % | 43 % | 29 % |

The 500 m was chosen to match the first three columns, so those are a fit and not a proof; other real
maps would test it.  ⚠ Not there yet: too few valleys and too many ridges, and no area pushed for so
long that it is a broad field.  Only the coast is taken over from today's worlds.

| Phase | Gate |
|---|---|
| **A6** — the trial | **Done** 2026-12-28: the table above |
| **A7** — in `hex_terrain`'s `terrain_world`, with the push as a routine a program can replace | **Done** 2026-12-28: every cell drains to the sea or the rim, water runs along the mountains and out through them (`@HXT-017`) |
| **A8** — the game's worlds made by it | **Done** 2026-12-28: worlds 1, 2 and 4 driven, new pictures and maps |
| **A9** — coasts, rivers and wet land (below) | the outline bends less than its cells do; a mouth is a funnel; land stays land; a lake is level; pictures of each.  **Done** 2026-12-28 (`@M120`), but for how the dunes look from the seat: they are low |

#### Coasts, rivers and wet land  `@X392`, `@X393`, `@X394`

The owner, 2026-12-28, in the order it was said.  Rivers have no estuaries where the flood pushes
in, and the coast still shows its hexes; land pushes forward against the sea outside the estuaries,
which makes a much smoother outline; there are dunes on the coast, and big rivers dump huge amounts
of mud there.  Rivers grow wide too quickly, and not wide enough where many have joined; how
unpredictable their courses are is already good.  Lakes lie mostly among hills and mountains where
rivers combine, and seldom grow large; on flat land they drain, and the same places are moors.

| What | How |
|---|---|
| **Coast** | the outline follows how much land lies round a place, two cells far; bays fill in, never so that two lands meet |
| **Beach and dunes** | on low coasts, in rows behind the beach |
| **River width** | nearly as fast as its water grows: a brook stays one hex wide |
| **Estuary** | sized on Britain's firths, which drain as little as our rivers do: the Forth 1000 km2 and 3 km wide, the Severn 11000 and 9.  Hardly any where a river comes down steeply |
| **Mud** | a great river builds land into the sea, broken by channels and lagoons as round New Orleans |
| **Lakes** | a third of the places among hills where rivers combine; one in six runs far up its valleys |
| **Moors** | half of such places on flat land, with pools |
| **Inland sea** | the Zuiderzee: the dunes keep the old coast line as islands, and the sea takes the low land behind.  It takes the silt of a Rhine, Nile or Padma, so none of our worlds has one (`sh_inland`, 100 000 km2) |

In the game a hex is still water or land, but its corners at the water are drawn on the water's own
line, so no shore shows the grid (`tests/35_w6_the_coast.loft`).

![Two worlds, and the mouths of two great rivers in each](../../probe/w0/coast.png)

A large lake in low land is otherwise made by people, so it comes with building, not here.

#### In the game  `@X386`

The owner, 2026-12-28: the goal for now is a working world to drive around in, made with these
algorithms.  `make play WORLD=<seed>` is that: 100 x 70 cells, 150 by 91 km of land and 13 by 8 km to drive, four
continents of `examples/world.json` (an example, `@X385`), about two seconds to make.

- **The land is coloured by what it is**: rock where it is steep, stone and snow where it is high.
  Only the riding view does this; the rules and the editor's colours are as they were.
- **`hex_terrain` 0.1.11 comes from the registry** since 2026-12-29; the copy in `lib/` is gone.

![Seeds 1, 3 and 5 from the seat](../../probe/w0/drive.png)

**Which continents dryopea ships, which of them touch and what each asks of a player is decided
right before shipping, not now** (`@X385`).  Until then every continent here is an example that
shows the routine works.  The orbit screen is A5.

| Phase | Gate |
|---|---|
| **A1** — the detail put right (`@D010`) | **Done** with A2: the library's own numbers for detail and rise |
| **A2** — dryopea's world made by `terrain_world` | **Done** 2026-12-28 (`@X386`, `@M116`): six seeds driven eight ways, and seen in the window |
| **A3** — terrain by height and place | each band's shares within 10 points of the real map's |
| **A4** — troughs, notches, hanging valleys, lakes | the cross-section table above, measured on our land |
| **A5** — choosing a continent from orbit; they come from `examples/world.json` already | a `.keys` scenario that chooses the ice and lands on ice; joins are in the same file |

⚠ Not shown: under half
of the real map's cells have a named terrain, and few are high valleys (56 in the table above).
Coast and lowland have no real map here; Wales is crawler's candidate.

## The great trees  `@X366`

The land is the Alps; the trees are what makes it not Earth.  The design exists:
a trunk about **10 hexes wide (13 m)**, tapering to 5-7, lying **horizontal**,
with bark too hard to chew and sides too sheer to climb.  What this plan adds is
how a trunk is laid on the triangles.

- **A tree is a form of a biome, not a biome.**  Hill side, river land and the
  lower meadows each have a wooded form beside the gentle and the faced one.
  Ice and stone rush have none.
- **A trunk is longer than one triangle, so the SIDE owns where it crosses**: its
  point, height, width and direction.  Both triangles read that one record, as
  crawler does for a river's crossing.
- **Rivers run along the sides, so a trunk that crosses one is a bridge** over
  the river, or over the gorge when the triangle is faced.
- **A trunk may be the way up a faced triangle** needs: laid from the lower ground
  to the ledge above, at a grade the vehicle can drive.
- **Trees keep their true size.**  Land is compressed (open question 1); a trunk,
  like a building, is not.
- **A trunk's top is ground**: driven on, and a cramped base site.  It needs a
  `bark` row in the palette.

### A tree has a height of its own, and it is older than the road  `@X378`

The owner, 2026-12-28: the trees are mostly older than the roads.  They do not follow the
hills neatly: they grow above ground where a point close enough holds them, so they span steep
valleys.  Their ends usually grow up, until gravity pulls them down for want of support.

![Six trees from the side, at true scale: tips that climb, arches, stems that rest on a ridge and hang over the valley](../../probe/w0/spans.png)

**The rule, from the middle to both ends** (`probe/w0/spans.py`): a tip climbs; the longer it
has gone unsupported, the harder it is pulled down; where it meets the land it is held, and
climbs again.  The old middle climbs less than the ends.  Two numbers set it: how long an arch
is on level land, and how high.  Humps up to 3 m the stem lies sunk in.

Over 4223 trees on four worlds, arches 8 trunk widths long (`@M109`): 84 % of the ends are
off the ground, and 37 % of the stem has 4 m or more under it, enough for a road.  Roads laid
with no eye for trees meet one 143 times.  30 pass under as they lie; the others find an
opening, or the tree's end, 16 m along it as a rule, 40 m in nine of ten and 184 m at most.

- **So the order is land, trees, roads.**  A road moves to the nearest opening or goes round
  the end.  It cuts a tree only where both cost more, at a price like a tunnel's.
- **A tree is grown whole, once, when the world is made**, as rivers are.  How high it stands
  at a side depends on where it was last held, which may be two triangles back.  The side then
  records the height with the place, and tiles stay independent.
- **It lies in a level of its own** (`hex_voxel`, § Bringing them into the libraries), with the
  land and whatever drives there underneath.  Until then a trunk is solid in the simulation.
- **A trunk closes less land than was feared**: with openings under it a ring is seldom shut.
  The flood fill of W3t still decides.

⚠ Assumed: an arch 8 widths long and about half a width high.  Lengths of 5 and 12 change
little: 44 and 32 % of the stem.  ⚠ These counts are for mountains with the ridge detail put
right; the game's own land is far too steep (`@D010` in [`PROBLEMS.md`](../../PROBLEMS.md)).
On it 45 % stands clear and 47 of 143 roads pass.

Insects, sap, hearts, acid pools and the coast's floating trees are not in this plan.

## Invariant gate

| phase | expected | invariant | must be refused |
|---|---|---|---|
| W1 | every existing scenario measures the same | no height layer = height 0 | a height under a hex that has no ground |
| W2 | seed 1 gives one fixed checksum, twice | same seed, same world | a world with no land to land on |
| W3 | `D` = treads + faces, per triangle | shared sides equal from both triangles; water never flows uphill | a river bank below its water |
| W3t | a trunk's crossing is the same from both sides | one trunk, one record; width never under its taper | a trunk that dams the only way through a map |
| W4 | mesh height = simulated height at every centre | one height, one reader | a crack at a chunk border |
| V1 | the bike at scale `s` is the full-size one × `s` | scale changes no shape | an outline off the 30° system |

## Phases

**The owner's order (2026-12-27, `@X369`): move through a 3-D world first, then
basic base building, then the game elements, added and tested one at a time.**

| Step | What you can do when it is done | Phases, in order |
|---|---|---|
| **1. Move** | `make play WORLD=<seed>`: drive over seeded hills to the sea | W1, W2, W4, W5; then W3 for the biomes and cliffs, and V1-V3 for the bike |
| **2. Build** | put walls and towers on that ground, from the vehicle | B1 |
| **3. Play** | waves, crew, salvage and the rest come back one at a time, each with its scenario on the new ground | W3t, W6, then `plans/ROADMAP.md` |

The ground comes before its variety: W4 and W5 draw and drive plain hills with
the biomes as colour, and W3 then replaces the plain slopes with triangles.

| Phase | Effort | Verify | Status |
|---|---|---|---|
| **W0** — do seeded Ortler worlds hold what was asked? | S | `bash probe/w0/run.sh` | **Done** |
| **W0b** — the editable set, turned, with contested borders | M | `bash probe/w0/run.sh` | **Done** |
| **W1** — a ground height per hex, read by `passable` and nowhere else | M | all 78 scenarios and 3 GL fixtures unmoved, plus one new scenario on a hill (`a-hill-and-a-cliff`, `tests/35_w1_the_land.loft`) | **Done** |
| **W2** — the seeded coarse world in `src/` | M | checksum per seed; bands against crawler's `tuned-defaults.md`; lakes counted (seed 1 made 59, and `@X313` warns of too many) | **In the game**; `tests/35_w5_the_ride.loft` compares two builds of a seed.  The bands and the lake count are not checked |
| **W3a** — steep land as crags with stone glides | M | the library's test of `terrain_crag_at`, `tests/35_w3_the_cliffs.loft`, `tests/35_w4_the_smooth_ground.loft`; the drive | **Done** 2026-12-28 (`@X387`, `@M117`) |
| **W3** — the rest of the triangle set in the game: `faces.json` read and turned, for the great walls | H | shared sides equal; `D` conserved | Open |
| **W3t** — the great trees: wooded forms, grown with a height of their own, trunks across sides, the `bark` kind | MH | crossings equal from both triangles; the flood fill again, with trunks as ways up and as obstacles | **In the game** as obstacles and arches (§ The great trees in the game); to do: their tops as ground, the flood fill |
| **W4** — the ground drawn smooth: shared corner heights, and faces where it is too steep | H | `tests/35_w4_the_smooth_ground.loft`: no cracks, and mesh and simulation agree on height.  No GL fixture: the sun breaks the gate's exact colours | **Done**; stone rushes move to W3 |
| **W6** — edit triangles in the game's editor: drag a way's points, see it turned six ways, save the file | MH | an edited file loads back equal; a faulty edit is refused with its reason | Blocked on W3 |
| **W5** — `make play WORLD=<seed>`: land and drive, the window of land following the vehicle | M | a `.keys` scenario that drives further than one window; the frame time while driving | **Done on stepped ground**, ahead of W4: the window is followed in `tests/35_w5_the_ride.loft`, not in a `.keys` file |
| **B1** — basic base building on that ground: order walls and towers from the vehicle, seen in 3-D | M | a base built on a slope in a `.keys` scenario; its walls stand on the hill | Open |
| **V1** — the hoverbike's builder and file reach dryopea as a shared library | M | built at scale 1 and at dryopea's; equal × scale | **Done 2026-12-28**: `src/hoverbike.loft`, `src/model.loft`, as source in dryopea (`@X388`) |
| **V2** — it replaces `cat_hover_unit` for the player and the crew | MH | a GL fixture; entity pixels still classify with several materials | **Done 2026-12-28**: `src/model_view.loft`; the GL gate keeps the boxes in their one colour a class |
| **V3** — rotors spin, the cap opens, the driver sits | M | the pose sweeps of `tests/20_a4` on the new part | **Done 2026-12-28**: `tests/35_v1_the_hoverbike.loft` |

**What W1 settled.**  The height is a field of the painted hex, so sea cannot have
one, painting keeps it, and maps save it.  It is stored in steps of 1/256 m: with
heights taken as they come, rounding made a 3 m wall unclimbable for an insect at
60 of 29 999 altitudes tried.  ⚠ Robots with no way up stand at a cliff's foot for
ever, as they do at sea; since `@X387` a cliff need not have one.

**What W4 settled**  (`@X370`, `@M101`).  A step the vehicle can drive is drawn as a
slope, a steeper one as a face, and the rider follows the drawn surface.  It is
dryopea's mesher and not `hex_ground`'s, which averages every corner over all its
cells and would lean walls and cliffs into ramps; a joining rule there would let it
go.  Flat maps draw as before: the older mesh tests and the 3 GL fixtures did not move.
A mountainside steeper than 17° was a stair of hexes until W3a.

⚠ **V2 meets `@X074`**: entities are drawn in one flat colour per class, which is
what lets the GL gate classify every pixel.  The bike has a body, glass, a seat,
lights and a driver, so the gate keeps the old boxes, and the game draws the bike.

### The hoverbike in the game  `@X388`

`src/hoverbike.loft` is tile-world-game's builder with dryopea's joints: the cap and the four
rotors are bones, the driver is posed once and rides on the body.  `src/model.loft` is what it
builds and what anything else can be: triangles in their own colours by bone, also made from any
catalogue part (`model_of_part`), so **towers, their tops, the enemies and the crew** can move to
it one at a time.  `src/model_gl.loft` uploads a model once and draws it any number of times.
The player's bike and the crew's are the same model, the crew's bluer and darker.

⚠ **Cost**: a fighting tick already takes 183 of 667 ms on 4225 hexes (`@M098`).
The played window stays at that size; land beyond it is drawn, not simulated.
A larger window waits for [`plans/22`](../22-the-field-cache/README.md).

## The land on the libraries  `@X371`

The owner, 2026-12-27: use as much of the library routines as possible instead of
versions of our own, above all for chunks of the world and the meshes made of them.

**The invariant.**  *A tile of land is one `hex_ground::Ground`, made from the seed
and the tile's place alone.  Nothing changes it; what players do lies over it.*
From that follow: the same land whichever way you came, buildings that stay, a save
that is a seed plus the changes, and a land mesh that is baked once.

| What | Library routine | What goes from dryopea |
|---|---|---|
| A tile, 32 × 32 and one hex round it | `hex_ground::ground_new`, over `hex_field` heights and labels | the 32-hex patch in one table, `land_lay` |
| Which tile a hex is in | `gridmesh::chunk_of` | — |
| Heights, rivers, water | `hex_terrain::terrain_sample` | `land_river_dist` (U1), `land_flows` (`terrain_flow_to`), index sums (`terrain_idx`) |
| Tile to triangles, and their light | `ground_cell_triangles`, `ground_normal_at` | `top_face`, `shape_up`, `corner_up` |
| Height under the rider | `ground_height_at` | `ground_surface_at` |
| Cliff faces | `hex_ground` with U2 | `corner_height`, `side_faces` |
| Walls and piles on the land | `hex_edge::prism_add` | their share of `ground_mesh.loft` |
| Moving, sliding, stepping up | `hex_walk::walk_step` | `ride_to` and the slide in `ride_step` |
| Easing | `fixstep::approach` (already) | — |
| Distance to a line | `hex_body::seg_dist` | `land_seg_dist` |
| Upload and draw | `graphics::GroupMeshes` (already) | — |

**What stays dryopea's**, because no library has it: the Ortler height curve, the
biome contest, where to land, the far land, and what may enter a hex.

**How it meets the game.**  Ground is asked through two functions, `lookup_painted`
and `level_at`.  They answer from what was painted, and from the tile under it where
nothing was.  Painting sea over land gives the land back.  Everything that walks the
`painted` table (save, undo, compare, `.keys`) then sees the changes only, which is
what those want.  An authored map has no tiles and behaves as today.

**One rule for entering a hex.**  `can_hover` keeps deciding.  The edges it refuses
round the rider become `hex_walk` stretches, so the library moves the body and never
decides what is a wall.

### What was measured first  `@M102`

One 32 × 32 tile at the landing place of seeds 1 and 3, compiled, on a busy machine:

- **Two neighbouring tiles meet exactly** (0 m apart along the shared side).
- **`hex_ground` draws gentle ground the same as ours**: 1205 of 1205 hexes.  It takes
  4-6 ms for the tops; ours takes 13-19 ms with the faces included.
- **Beside a step too high to drive it leans the corner**, by up to 0.76 m, at 646 of
  843 hexes.  So U2 is needed, and until it is released our corner rule stays.
- **Filling a tile takes 29-127 ms**, too long for one frame: it is spread over frames
  and starts before the tile is reached.
- **`hex_walk` slides along a wall met at a slant, stops 0.4 m short of it, climbs it
  with a 3 m step and drops off its top**, in 4 µs a frame.

⚠ Not measured: more hexes simulated at once.  A fight already costs 183 ms on 4225
(`@M098`), so the simulated window stays as it is and tiles beyond it are only drawn.

### Additions the libraries need

| | Where | What | Until then |
|---|---|---|---|
| **U1** | `hex_terrain` | make `ts_rdist` public; answer a lake's own level | `land_river_dist`, `land_lake_level` stay |
| **U2** | `hex_ground` | corners that join only across steps up to a given height, and the faces between | `corner_height`, `side_faces` stay, on a `Ground` |
| **U3** | `graphics` | take one group out of a `GroupMeshes` | emptied tiles stay behind as empty buffers |
| **U5** | `hex_terrain` | `const` on what `terrain_idx` and `terrain_flow_to` only read | four functions of `land.loft` take a plain map |
| **U4** | `mesh3d` | `mat4_rotate_z` | `ride_matrix` writes four numbers |

moros has the tile store (`hex_voxel`) and the sloped mesher (`hex_mesh`) too, both
unpublished.  U2 is written so that moros can take it: its corner rule leaves a gap
where one hex joins two that do not join each other, and ours does not.

### Phases

| Phase | Effort | Verify | Status |
|---|---|---|---|
| **L1** — the small swaps: `seg_dist`, `terrain_flow_to`, `terrain_idx` | XS | six seeds: every hex of a sample the same as before | **Done** 2026-12-27: 4608 hexes of each of six seeds the same |
| **L2** — tiles of `Ground` under `lookup_painted` and `level_at`; filled ahead, a few rows a frame | MH | the same land as `land_at`; a wall built, left behind and found again; all scenarios unmoved | **Done** 2026-12-27 (§ What L2 and L4 settled) |
| **L3** — the tile's mesh from `hex_ground`, walls and piles from `hex_edge` | MH | no cracks; crossing a hex bakes nothing; the 3 GL fixtures unmoved | Blocked on U2: `hex_ground` leans the corners of a cliff.  Crossing a hex already bakes no more than two small tiles a frame (L2) |
| **L4** — riding through `hex_walk` | M | the tests of `35_w5_the_ride`, unchanged | **Done** 2026-12-27 (§ What L2 and L4 settled) |
| **L5** — U1 to U5 released and the stand-ins deleted | M | no routine named under *what goes* is left in `src/` | Needs the owner's word: other repos |

### What L2 and L4 settled

- **Riding no longer hitches.**  Before, crossing a hex cost about 28 ms.  In 2400 frames
  on world 1 the land work took 4.3 ms and the drawing's upkeep 2.8 ms at worst; no frame
  went over 16 ms.  The first frame of a world takes about 0.8 s, once.
- **The mesh tiles stay 8 x 8** (`@X096`): a tile of land is baked sixteen small pieces at a
  time, two a frame, from 40 hexes away.  A piece waits until the land one hex round it is
  there, or it would end in a cliff to the sea.
- **The game is played on as much land as before**: `flow.loft::sweep_ground` stops at
  `LAND_REACH`.  Land beyond it is drawn and answered for.
- **The vehicle has a width**, 0.33 m each side.  It was a point, and stood half inside
  the cliff it rode along.  More would not fit a gate one hex wide, which is 0.75 m where
  two hexes meet; so its rotors still reach over a wall's edge.
- **An edge the rule refuses is a wall for the library**, and the rule is asked once more
  about the hex it ends in.  96 hexes entered on world 1, none against the rule.
- Going over a cliff pushes the vehicle clear of its foot, up to 0.4 m in one frame.

W3 and B1 come after L3: cliffs are made on these tiles, and building needs them kept.

## Placing the triangles, in `hex_terrain`  `@X372`

The owner, 2026-12-27: more rules will come that align the way the trees do, and the
placement belongs in `hex_terrain`, beside the cells, rivers and noise it reads.

**The invariant.**  *What crosses a side is a list of spots, settled by the side from
what its two triangles send there, and both triangles read it.*  A spot says which rule
crosses, at what point, in what **direction**, how wide and how high.  So nothing laid
over a side stops or bends there, whichever triangle or window it is seen from.
How the spots are settled is § When the two sides send unequal numbers.

### What was measured first  `@M103`

The probe keeps only the crossing POINT on the side.  Every side on land of seeds 1 to 4:

| | Sides crossed | Stop dead at the side | Go on, but bend over 30° |
|---|---|---|---|
| Trunks | 1758 | 46 | 1104 of 1712 |
| Cliffs | 1646 | 29 | 1059 of 1556 |

300 sides hold a trunk and a cliff at once, and nothing says which gives way.  So the
side must also settle the direction, what happens where the neighbour sends nothing, and
an order between rules.

**The set as drawn can carry a direction.**  Every layout was bent into a curve that
leaves each side up to 40° off square (1296 cases): none leaves its triangle or comes
within its own half width of a side it does not cross.  The check can fail: it does when
a curve points out of the triangle, and for a trunk four times as wide.

### When the two sides send unequal numbers  `@X373`

The owner, 2026-12-28: a biome can hold several trees, so one triangle may send two over
a side where its neighbour sends one.  The extra one ends, and never exactly on the
line; the others connect at the closest common spot and grow towards it from the start.

![Two seeds.  Yellow: a spot where two triangles' trees join.  Red: a tree that ends.  White: roads](../../probe/w0/trees.png)

1. **Each triangle draws its piece as if it were alone.**  Its trees say where along a
   side they would cross.  Any piece may lie beside any other, so the set needs no
   variant for each combination of sides.
2. **The side pairs them**, closest first in total and in order along the side, so pairs
   never cross.  Two trees further apart than a third of a side are no pair.
3. **The spot is where the straight way between the two trees crosses the side.**  Both
   pass it in that direction.  Halfway between the two wishes looked worse: trees came to
   the line and bounced off it.
4. **A tree left over ends 120 to 330 m from the line**: half of them short of it, half
   past it where the neighbour has trees and room.  So the line itself does not show.
5. **The curve is a B-spline over the points**, which cannot leave the triangle they lie in.

Measured on four seeds (`@M104`, `probe/w0/trees.py`):

| | |
|---|---|
| Sides where one sends one and the other two | 956: one joined and one ended at every one |
| Sides with two from both | 465: both joined at every one |
| Sides with one from both | 582: 562 joined, 20 too far apart |
| Sharpest bend at a joint | 3.7° |
| Nearest an end comes to the line it was heading for | 117 m |
| Trees touching another | 56 of 6670 parts |
| Turns tighter than the trunk is wide | 316 parts |
| Length of a tree | 0.8 km typical, 1.8 km one in ten, 5.1 km at most |

What P2 still has to settle: the 56 that touch (two leftovers ending in one triangle do not
see each other); the tight turns, most of them leftovers that end past a line; and that
one drawn tree in five became too short to lay, so a wood is thinner than its pieces say.
⚠ **One tree in the four worlds is a closed ring.**  A trunk cannot be climbed, so a ring
seals the land inside it, as a cliff does.  The flood fill of W3t must include the trees.

### Trees that split  `@X397`, `@M123`

The owner, 2026-12-28: triangles with more than one tree, or with a tree that splits, so that
the world holds more interesting forms than single lines.  The picture above has them.

- **A limb is a way that starts on another way** of its piece: `off` names which, `t` how far
  along.  It runs with the trunk first and then bends off, two thirds as thick.
- **A limb crosses a side like any tree**, so it may join the neighbour's trunk and a tree
  grows on through several triangles.  Where a limb meets a trunk both are a limb's width.
- **Sixteen pieces, seven of them new**: a limb across, a split in two, two crowns, a pair of
  which one has a limb, one that lies inside and splits, and three that lean together.

The table above is from before this.  In the trial four times as many parts touch another tree and three
trees close a ring.  The library does neither: a stroke ends before one it does not belong to, and a
side does not join two that already hang together.

### Roads use the same mechanism  `@X374`

The owner, 2026-12-28: this is more universal, so it should also work for roads.  It
does, with nothing changed in what a side does.  Two things differ, and both are data:

| | Trees | Roads |
|---|---|---|
| **What a triangle sends** | a piece it picks for itself | the sides its route crosses |
| **What a leftover does** | ends off the line | there is none: a route crosses a side from both triangles |
| Its width | tapers to an end | the same all along |
| Its points inside | the piece's | halfway between its two sides, so a row of triangles gives a straight road |

**A road needs a reason to be somewhere, so it is routed once over the whole coarse map**,
as the rivers are, before any tile is made.  A tile still reads only its own triangle and
sides.  Places are joined by the cheapest way, and a way already laid costs nothing more,
so roads run together and fork.

Measured on the four seeds with nine places each (`@M105`): 534 pieces of road, all 516
crossings joined, none ending at a line, 14 forks, 2.2° the sharpest bend at a joint, 17
to 20° of turning a triangle (59° when they ran through the middles).

**Rules meet, so they need an order.**  229 of 6670 parts of trees lie over a road, 25 of
those at a side.  Rank decides which is laid first, and the later one gives way.  ⚠ The probe prices land by its
biome alone; the game's roads must also keep under the grade the vehicle can drive.

**Settled for trees and roads (`@X378`)**: the trees were there first, so the road passes under
one, or round its end.

### What the robots built: mines, factories, roads, railways  `@X375`

The owner, 2026-12-28: the robots built these for their economy, so they have to connect,
over several cells; we can make enough triangles to solve that puzzle.  They are the nodes
and edges of [`docs/ROBOT_ECONOMY.md`](../../docs/ROBOT_ECONOMY.md) § The graph.

![Two seeds.  Red: mines.  Yellow: factories.  Black: railways.  White: roads](../../probe/w0/puzzle.png)

**The order that makes it solvable: places, then routes, then triangles.**  A route settles
what crosses each side; a triangle is then looked up by its three sides and what stands in
it.  With one piece for every such type nothing is searched and nothing can fail to fit.
Choosing triangles first and hoping their sides meet is the puzzle that can get stuck.

**Enough is 47 types** for roads and railways, turned and mirrored: 9 without a place, 19
round a mine, 19 round a factory.  Four worlds used 20 of them, and ten made up 96 %.  So
the common ones want variants, and the rare ones may share one plain piece.  Trees are not
in the count: they fit beside anything (§ When the two sides send unequal numbers).

**But triangles alone do not join them: the land is too steep** (`@M106`).  Of 14 mines set
anywhere steep, a railway of 12 % reaches 1, 1, 5 and 6 on seeds 1 to 4.  Two things mend it:

| | Steep land that can hold a mine |
|---|---|
| Mines only where a line can come, plain pieces | 15 to 43 % |
| The same, with a **climbing piece**: the line laid in loops, three times as long | 59 to 82 % |

A mine is set where a factory can be reached, so every one is joined by construction.  With
climbing pieces a line is 16 to 24 triangles long as a rule and 73 at most, and a fifth to a
third of its triangles climb.  So each type with a railway also needs a climbing form.

⚠ Assumed: 12 % and three times.  ⚠ Not looked at: water too wide to bridge (some factories
lie on land of their own), a limit on how far a mine may lie from its factory, the curve a
train can take (`@X356`; the probe only makes tight turns dear), and carbon plants and
military bases, which would add places but no new kind of crossing.

### On the worlds the game makes  `@X395`

The owner, 2026-12-28: the overland maps look good enough, but trees, mines and roads are not on
them.  Tried on worlds 1 to 4 (`probe/w0/places.py`, `@M121`), with the rules above unchanged:

![World 1, and 30 km of it.  Brown: great trees.  Red: mines.  Yellow: factories.  Black: railway.  White: roads.  Purple: tunnel](../../probe/w0/places.png)

- **Trees stand in woods**, not evenly: about half the plains, meadows and hills below 1500 m, in patches.
- **All 26 mines of each world reach a factory by rail**, and every place has a road.  373 to 435 km
  of railway and 588 to 656 km of road a world.
- To put right in the library: some trees lie in lakes, and a road cuts a lake's corner, because a
  triangle knows only that its three cells are dry.  Both must ask the lake's own outline.

So the next step is P2 to P2m below, straight into `hex_terrain`, then the game reads them: first
the lines on the ground, then the great trees as bodies, then mines and factories as places.

### Roads and railways in the game  `@X396`, `@M122`

![World 1 with the ways the game lays; a tunnel, a crossing, a coast line](../../probe/w0/ways.png)

The owner, 2026-12-28: roads are easier on flat land and link interesting places to the
factories; railways are for the long stretches, and a network, because no mine has every
material.  Rough work is done at the mine, half-fabricates in factories of their own, normal
robots in others, and the big ones in yards like shipyards.

- **The chain is data**: `examples/economy.json` names the materials, what each part is made of,
  what robots are made of, how many places a world has, and the price of a road and a railway.
- **`src/places.loft` sites them** and says which are joined.  A place no way reaches is not built.
- **`hex_terrain` finds the courses.**  A way crosses the sides of triangles at spots both triangles
  agree on; a search over side, height and direction finds the cheapest course, laid ways are
  cheap to use again, and none turns back in a point.  Afterwards the ways are drawn out
  straighter and brought down to the land.
- **The ground is levelled** under a way and round a place (`land_built`), with cuttings and banks;
  `src/ways_view.loft` draws the surface, the rails and the tunnel mouths along the true curve.

Open: climbing loops.  (A way over water was a dam until § Bridges, `@X401`.)

**After that came the great trees as bodies**: the next section.

### The great trees in the game  `@X397`, `@M124`

![A tree that forks and goes on, a crown over stony land, a road under trees, and part of world 1](../../probe/w0/great_trees.png)

- **The pieces are `triangles/trees.json`**, drawn by hand as before.  `hex_terrain::terrain_pieces_lay`
  turns them onto the map and joins them at the sides; it knows no tree and takes any piece.
- **They stand in woods**, below 1500 m, on every biome whose `trunks` is true.  None lies in a lake or
  the sea, and moors have none; rivers they cross.
- **`src/trees.loft` grows them** as § A tree has a height of its own says, over joints and forks.
- **Ways go first, for now.**  A tree rises over a way it crosses, so there is always 3 m to ride under.
  One that lies along a way or in a yard is left out, and so is one that would touch the ground nowhere.
  The rule stays `@X378`: the trees were there first, and the road should look for its opening.
- **A trunk is in the way.**  A hex it lies on, or hangs less than 2.6 m over, is shut to the vehicle, the
  crew and the robots alike; under an arch they all pass.

⚠ Not yet: a trunk's top is not ground, so nobody drives on it (`bark`, and a level of its own); a
stem does not hide what is behind it from a tower; the camera can end up inside one; and the flood
fill has not been run with trees in it.

### Tunnels, mines and buildings  `@X398`, `@X399`, `@M125`

![A tunnel, two mines, a hall, factories and the dock of a big robot, in the game](../../probe/w0/works.png)

The owner, 2026-12-28: mines with round openings and ceilings, factories and yards with the
building routines of tile-world-game; tunnels need round ceilings, mines may have beams instead.

- **A tunnel and a mine are one thing, a bore** (`src/bores.loft`): a line with its own floor and
  walls under land that stays land.  The rider goes under at a mouth and comes up at one; what lies
  above has no say meanwhile.  `hex_walk` moves the rider there too.
- **The land over it is raised** where the ceiling would show, and the cutting before a mouth ends in a round.
  It is not meshed again: the shader leaves it out in the first 7 m of the four nearest mouths.
- **Buildings are data**, `examples/works.json`: a hall, a round hall, a tank, a chimney, a heap or a dock,
  with sizes, gate and roof.  `works_site` finds each a spot in the yard, on one of twelve headings, clear of
  the ways and of each other, so one can ride round all of them and in at a gate.
- **Walls are met as trunks are**: the hexes they fill are shut to everybody.
- **The camera** goes low and close under a ceiling, and comes nearer when a wall stands behind the rider.

Open: robots do not go into bores; a tunnel that meets another underground ends in rock there; halls
stand still, nothing is made in them; no train runs.

### Full size  `@X400`

The owner, 2026-12-28: rivers look 3 m wide and are 200 m in life, mountains look like hills of
50 m, a great tree is smaller than one old tree that fell, dunes can be 50 m and look like 50 cm.
The land has to feel huge, with long views, and the rider tiny in it.  Roads, tracks and tunnels are right.

**The cause was one number**: 15 m of land was drawn on a hex of 1.3 m, so all of nature stood at 1 : 11.5
beside a bike at 1 : 1.  **The rule: a metre of land is a metre drawn.**  Nature keeps its size in metres of
land, and what the robots built keeps the size it is drawn at now.  The maps do not change.

| Step | Gate |
|---|---|
| **S1** one measure: `LAND_SCALE` goes; yards, beds and tunnels in metres as drawn; trees and lies in metres of land; ways cut into finer, shorter stretches | the tests of W1 to W9 at the new size; a river as wide drawn as the map says |
| **S2** long views: nested rings of tiles, each twice as coarse as the one inside it, out to 60 km; haze as air has it; no jitter 100 km from the corner of the map | a mountain 30 km off is on the horizon; a tile costs a frame under 4 ms; riding at full speed never shows a hole |
| **S3** pace: speed grows the longer one rides on, to about 180 km/h in the open, and is as before beside things | 5 km of road in under three minutes; no wall is ridden through at top speed |
| **S4** nature worth its size: the least river, dunes to 50 m, crags at two sizes, ground that is not smooth from the seat | pictures from the seat beside the owner's numbers |

What could prove it wrong: the cost of the land at 40 hexes a second (measured first: 7 µs a hex, so
5000 hexes a second is 35 ms of each second); numbers kept in 32 bits at 150 km (8 mm apart: enough for
things that lie still, not for what moves, so the camera's place is taken off first).

**Built 2026-12-29** (`@M126`).  What full size brought to light, none of it to be seen at the old one:

- **A way has to follow the ground.**  It may lie 40 m under the land, and at full size nearly every rise
  is that high, so lines ran in cuttings and tunnels all the way.  `way_follow` lays each as near the
  ground as its grade allows, between the ends, bridges and tunnels that are held.
- **What was built has to be in the far land too** (`far_built`), or grass hangs over a cutting.
- **What a level leaves out has to be there in the finer one, every frame**: looked at only between tiles,
  strips of sky opened at full speed.
- A tunnel goes on from line to line until the hill ends, and a part of one is judged by its nearest point.

⚠ Open: far rivers break up where samples are further apart than they are wide; a world opened with `loft --native` cannot keep up, so `make play WORLD=` builds with `--ship`.

### Bridges  `@X401`

Until now a way over water lay on a dam.  World 1 has 126 crossings; 116 are under 30 m wide and
the longest is 118 m.  Their decks lay between 10 m under the water and 147 m over it, because a
bridge kept the rough height the route search gave it.

**The rule, moros' own** (`road_span`): a way is never laid on water; it is carried over it with
room beneath, and what lies under it stays as it was.  moros' code itself writes hexes with several
levels into its own store, and this land has one height a hex, so the rule comes over and the code
does not.

**One idea: a deck is a line with a floor and sides, as a tunnel is.**  So `Bore` carries it, and the
rider goes over a bridge by the routine that takes it through a tunnel.  Bridges stand in a list of
their own (`spans`), so that nothing made for tunnels (ceilings, mouths, the land raised over them)
can take a bridge for one.

| Step | What | Gate |
|---|---|---|
| B1 heights | `way_follow` keeps a way clear of water, higher over wide water, and climbs to it within its grade | no deck under 2 m over its water |
| B2 where | the land decides, every 4 m: water, a dip of over 10 m, or another way beneath | no way lies on water |
| B3 land | nothing is heaped up under a deck; a bank slopes down from each end; hexes with too little room under it, or a pier, are shut | the river runs on under it |
| B4 riding | over it between its parapets, and under it where there is room | a ride across each kind, and one beneath |
| B5 drawing | deck, parapets, arches and piers down to the bed, seen from 3 km | pictures; frame times as before |

A road and a railway that cross far apart in height pass over and under each other instead of meeting.

**Built 2026-12-29** (`@M127`); `tests/35_w10_the_bridges.loft` holds the gates.  The dip came out at
15 m rather than 10, or a railway in the hills would hardly touch the ground.  Found on the way: the
step that rounds the lines (`way_fine`) had worked on copies, because `for l in [rails, roads]` walks a
list of copies; ways now have a point every 4 to 7 m.

⚠ Open: where a road crosses a ridge it may lie in a cutting of 80 to 210 m, for a road has no tunnels
(this is older than the bridges).  A railway line that is held at both ends can be steeper than its 10 %:
it then climbs evenly from the one end to the other (`way_between`), at the worst by 32, 31 and 18 % in worlds
1, 3 and 4.  In world 2 one line comes off a bridge over a lake and must be in a tunnel some 17 m on: 55 %.
Laying all ways of a world took 8.6 s in the `--ship` build on a busy machine (3.3 s before the lines
got their finer points, on a quieter one): it is waited for once, at the start.

### The ride has weight  `@X402`

Owner, 2026-12-30: the vehicle should follow the laws of physics, and there should be no reason in the
code for it to get stuck on terrain.

**Why it stuck** (`@M128`).  The ride asked `can_hover`, which refuses a hex more than 0.4 m over the
last: 17 degrees.  Untouched land is drawn as one slope up to 1.7 m a hex.  Between the two lay walls
nobody could see, a quarter of all the ground that rises.  Now `ride_stop` asks the drawn ground
(`edge_ends`): an edge stops the rider where there is a face in it, for as much of the edge as that
face is higher than the rider floats.

| | How it comes about |
|---|---|
| Downhill by itself | the cushion lays it along the slope, and its push is then square to the hill |
| Going forward | the rear rotors push harder, it tips up to 30 degrees, and the push that carried it drives it |
| Top speed | where the air and the cushion drag as much as that lean pushes: 50 m/s |
| A slope too steep | the hill tips it back further than its rotors tip it forward; no rule says so |
| A bend | a bank; what the bank does not hold slides outwards |
| Boost | the engines carry it: level, up at 5 m/s at most to 3 m over the highest land within a metre |
| Letting go, a crest, an edge | it falls at 7 m/s², and the cushion catches it |

| Step | Gate | Status |
|---|---|---|
| **X1** forces and faces | `tests/35_x1_the_forces.loft` | **Done** 2026-12-30 |
| **X2** a boost drains the battery, more than driving does; overload | the owner's numbers | Not started |

⚠ Open: a great tree that arches is ridden under with 3 m to spare, and a boost beneath it goes into
its bark: the ride knows which hexes a tree shuts, not how low it hangs.  The numbers stand in
`src/ride.loft`; how they feel is the owner's to say.

### The line has a height of its own: cut, half tunnel, tunnel, bridge  `@X376`

The owner, 2026-12-28: the roads tie into routines that exist, which build bridges over
rivers and half and full tunnels on steep ground; and those belong in our libraries.  They
are moros' (`lib/hex_editor`, `road_lay`).  You hand it a road height, and the land decides:
rock left above is a half tunnel or a tunnel, water below is a bridge.

**So a route must not follow the surface.**  With a height of its own (`crossings.py`,
`@M107`), mines set anywhere steep are joined 55 times in 56.  On open line it is 9, or 25
when the line may climb in loops.  So more than half of these mines cannot do without a tunnel.

**But a tunnel is much harder to make, and a detour costs work too**  `@X377`.  The owner,
2026-12-28: a road without tunnels is favoured where one exists that is not much longer.  So
a tunnel has a price, in lengths of open road: at 7, a tunnel is dug only when it saves more
than seven times its own length.  Four worlds, 56 mines (`@M108`):

| Price | Tunnel, triangles | Longest tunnel | Climbed in loops | All line | Farthest mine |
|---|---|---|---|---|---|
| 2 | 245 | 39 | 139 | 868 km | 46 km |
| 5 | 194 | 31 | 181 | 975 km | 48 km |
| **7** | **175** | **16** | **194** | **1026 km** | **48 km** |
| 8 | 163 | 12 | 209 | 1073 km | 102 km |
| 20 | 149 | 12 | 212 | 1130 km | 108 km |
| 1000 | 148 | 12 | 216 | 1142 km | 108 km |

**7 is the proposal**: against 2 it digs 29 % less for 18 % more line.  At 8 one mine's road
goes from 44 to 102 km, the much greater distance that is not wanted.  Past 20 nothing changes:
the tunnels left are the ones with no way round.  The price is the game's to set, for roads
and railways apart.  ⚠ Assumed: a high bridge costs 6, a river crossing 1, a line already
there 0.15.  A half tunnel is too fine for this map to see, and is not priced.

**A side then records a height for each line**, beside its place and direction,
because one line can pass above another.  The 47 types count what crosses, not how
high, so they stand; height is a number on the piece and not another piece.

#### Bringing them into the libraries

Tried, not guessed: `probe/w0/road/lift.py` lifts them out of moros into a package.  They
need 62 items, some 560 lines, and one store (`hex_voxel`, 3,200 lines, needing nothing).
moros' own 39 tests of them pass there, on both backends.

| Package, in `loft-libs-world` | Takes | State |
|---|---|---|
| `hex_voxel` (new) | moros' store: several levels to a hex | ready to move; the name was settled in loft-libs-world#13 |
| `hex_road` (new) | laying, cutting, roofing, spanning; and the water it crosses | to lift, with the four changes below |
| `hex_terrain` | the coarse route, now with heights, and the caller's prices for tunnel, bridge and loops | P2r, P2m |
| moros, lavition | nothing: they use the packages and drop their copies | after release |

Not into `hex_terrain`: laying writes hexes with several levels, and that package holds one
height a cell and depends on no store.

**What must change on the way:**

1. **A tunnel straight through a ridge is wrong today** (`probe/w0/road/ridge.loft`).  Its
   roof needs higher land beside it, and a crest has none; the crest stays open, and every
   hex behind it with it, so half the ridge becomes a trench.  Roofing any cut over 12 m
   mends it, and the 39 tests stay green.  moros has the same fault.
2. **A way to lay a known line.**  The editor lays a stroke at a time and evens out the
   whole road after each.  Land tiles are made apart, so that would differ from tile to tile.
   The route already keeps its grade, so this way lays each hex once and evens out nothing.
3. **The numbers come from the caller**: road material, width, headroom, bridge clearance.
   They are constants of the editor now.
4. **The decision apart from the writing**: a function from land height, road height and
   what is there to *open, roofed, tunnel or bridge*.  Then a game with another store can use it.

**In dryopea**, a land tile keeps `hex_ground`, one height a hex, and the tiles a line leaves
the ground in get a `hex_voxel` beside it.  A tile in `hex_voxel` takes 4.9 ms to
fill against 0.18 ms, so not every tile.  ⚠ Not measured: drawing a tunnel's inside.  moros' mesher does it, but it is
5,000 lines and leans on the whole editor, so only the walls and roof of a road should come.

### Who owns what

| `hex_terrain` | dryopea |
|---|---|
| turning and mirroring, variants, the curve through a way's points | the pieces: `faces.json`, `trunks.json` |
| the spots of each side, and which rule wins them; the routes between places | the rules: a new `rules.json`; the places roads join |
| the contest between biomes (`land_contest`) | the biomes, and which one a triangle is (`land_biome`: Ortler heights) |
| refusing a faulty set, with the reason | what a trunk or a cliff IS: height, ground, drawing |

It reads no files and knows no tree: the game hands it records.

### A rule, as data

| Field | Trunk | Cliff |
|---|---|---|
| `biomes` that allow it; where the other side does not, it ends | river land, meadow, hill side, coast, plain | all but water and plain |
| how many | by the weights of the pieces, `none` among them | every side that qualifies |
| `drop` over the side, least and most | any | over 0.4 m a hex |
| `height`, least and most | 5 to 2300 m | above the sea |
| `turn`: freely, or uphill | freely | uphill |
| `half` width, and the taper to an end inside | 5 hexes, to 55 % | 2 hexes |
| `sends`: a piece, or a route | a piece | a piece |
| `left over`: ends off the line, or cannot happen | ends | ends |
| `rank`: who has the side when two want it, and what the other does | above | below |

The values are the probe's; `biomes.json` holds the first row today as `faces` and
`trunks`.  Trunk above cliff is the probe's order too.  A trunk that is a cliff's way up
needs both on one side, so a rule may name another it shares a side with.

**A river is not a rule.**  It runs ALONG the sides, from cell to cell, where a rule
crosses them; `terrain_rivers` keeps it.  **Nor is anything that looks further than a
triangle and its sides**, like *no two great trees within 5 km*: that would make a
tile depend on land not yet looked at.

### The calls

| Call | Answers |
|---|---|
| `terrain_set_fault(set)` | why a set cannot be laid, or `""` |
| `terrain_place(t, p, set, biomes)` | once a world: each triangle's piece, each side's spots |
| `terrain_cover_at(…, x, y)` | the biome that wins there |
| `terrain_laid_at(…, x, y)` | each rule there: how far from its middle, how far along, in its gap or not |

### Phases

| Phase | Effort | Verify | Status |
|---|---|---|---|
| **P1** — the contest moves to the library | M | six seeds: every hex of a sample the same biome as `land_contest` gives | Open |
| **P2** — side records, pieces, rules and curves | MH | the measurement above, as a test: 0 end within 100 m of the line, 0 bend over 5°, 0 trees touching, 0 sides with two rules that do not share; the same spots from both triangles | Blocked on P1 |
| **P2r** — roads: routes between places, and what gives way to them | M | every crossing joined, no end at a line, every place reached, no grade the vehicle cannot drive | **In the game** by another road than P2: side spots and a search, no pieces (`@X396`); pieces remain for trees |
| **P2m** — mines and factories sited, railways, the look-up of a triangle by its sides, climbing pieces, a line with a height of its own | MH | every mine joined to a factory on ten seeds; every type a map asks for is in the set, or the set is refused; no grade over the limit | Blocked on P2r |
| **P2x** — `hex_voxel` and `hex_road` as packages, with the four changes | MH | moros' 39 tests on three ways of running; a level road through a ridge is roofed from side to side; one line laid in two tiles equals it laid in one | Not started |
| **P3** — a rule nobody planned for, made up in the test: a pipe, narrow and routed, that lies over trees and under roads | S | it takes rows of data and **no library line**; if it needs one, the split is wrong | Blocked on P2m |
| **P4** — released, and dryopea's own contest and the probe's placement deleted | S | the ride and the picture as before | Blocked on P3 |

W3 (cliffs) and W3t (trees) then only give height and drawing to what is already laid.

## Cross-repo coordination

- **The bike's builder** is LGPL code in tile-world-game.  dryopea is its second
  consumer, which is the bar for a library (`plans/10`).  The owner had it brought into
  dryopea instead (`@X388`); a fix made to one copy has to be carried to the other.
- **The `hex_*` family** has moved since dryopea last pinned it.  W2 and W4 add
  `hex_terrain` and `hex_ground`; anything missing goes upstream.
- **Data**: only 21 height percentiles of the Ortler are used, taken from EU-DEM
  (Copernicus).  Name the source wherever they ship.

## Open questions — the owner's

1. ~~How much world is one hex?~~  A hex is its own size: 1.3 m (`@X400`, § Full size).
2. ~~Where does the bike's builder live?~~  In dryopea (`@X388`).
3. **The bike's size.**  At full size it is 2.90 m wide and 3.28 m long; § D7
   settled 2.28 × 2.05.  This plan draws it at 0.79, which keeps the width.
4. **How common are the great trees?**  Assumed: about one in four of the triangles
   that can hold one, so a map usually has one in reach and never a wall of them.
