<!--
Copyright (c) 2026 Jurjen Stellingwerff
SPDX-License-Identifier: LGPL-3.0-or-later
-->

# The triangle set

The pieces the land is laid from ([`plans/35`](../plans/35-the-alpine-world/README.md)).
A triangle joins three neighbouring cells of the coarse world, 1.5 km a side.
Edit these files, then check them and look:

```bash
bash probe/w0/run.sh        # refuses a faulty set and says why; draws probe/w0/borders.png
```

| File | One row is |
|---|---|
| `biomes.json` | a biome: who it wins from, how far it creeps, what ground it lays |
| `cliffs.json` | how steep land breaks up into cliffs and loose stone: **the game reads this one** |
| `faces.json` | one way cliffs run through a triangle; only the probe reads it so far |
| `trees.json` | what great trees one triangle holds: **the game reads this one** |
| `trunks.json` | the first form of that, which only the probe still reads |

A triangle on the map is one row of each, laid over each other.

## Drawing a cliff or a trunk

A triangle has corners `A`, `B`, `C`.  A **way** goes `from` a side (`AB`, `AC` or
`BC`) `to` another, or `to` `""` when it ends inside.  In between it passes the
points of `via`: `b` and `c` say how far towards corners B and C, `A` being
`b` 0, `c` 0.  All of them lie inside, so `b + c` is under 1.

**Draw it once.**  A layout is turned onto the map: three turns, each also mirrored.

- **A cliff is turned uphill**: `A` is the lowest corner, `C` the highest.  So `AC`
  is the steepest side and always holds the cliff.  A cliff from side to side needs
  a `gap`, the part of its length that is the way up, or it seals off the land above.
- **A trunk turns freely**, so one drawn across `AB` and `AC` serves any two sides.

**Variants** are more rows crossing the same number of sides.  The place on the map
picks one; `weight` makes it more common.  The least the set can hold is four cliff
rows and three trunk rows; it has eight and five.

**Where a side is crossed is not in the file.**  The side decides, so the triangles
on both sides of it meet.  Trees are different (`@X373`): below.

## Drawing trees

A row of `trees.json` is a piece: all the trees of one triangle.  Its `ways` are stems and limbs.

| Number | What it does |
|---|---|
| `weight` | how often this piece is taken; `none` holds nothing |
| `from`, `at` | the side a stem comes from, and how far along it, from the first letter (0 to 1) |
| `to`, `end` | likewise where it goes; `""` ends inside |
| `via` | the points between, each two numbers: towards B and towards C |
| `off`, `t` | makes it a limb: which way of this piece it leaves (0 is the first), and how far along |

- **A limb's first point lies ahead of where it leaves**, or it turns back sharply.
- **Draw it as if the triangle were alone.**  The sides pair what comes from both, move the two to one
  spot, and end what is left over short of the line or past it.  So any piece fits beside any other.
- **How high a tree stands is not drawn.**  It is grown, from the land it lies on.

## Cliffs and loose stone

`cliffs.json` says how land that is too steep breaks up.  Change a number, start the game,
and look.  It holds for every biome whose `faces` is true.  Lengths are metres of land
(15 to a hex, and heights shrink by the same); slopes are metres climbed a metre.

| Number | What it does |
|---|---|
| `steep` | land less steep than this is left alone |
| `bare` | higher: more cliff, less loose stone |
| `patch` | how broad one cliff is before stone takes over; spurs keep theirs, hollows fill |
| `layer`, `uneven` | height from one ledge to the next, and how much that differs (0 to 0.45) |
| `ledge` | slope of a ledge |
| `rest` | slope loose stone lies at |
| `dip`, `fold` | how far the layers of rock are tilted and bent, so ledges climb and fall |
| `chute` | half the width of the stone chutes that run down between cliffs |

## Which biome wins

Where two biomes meet, the higher `rank` wins and reaches past its triangles by
`creep`, a part of a side (0 to 0.3), more in one place and less in another.  Every
rank is different, so one of two always wins.  `river_land` is laid along the
river's own curve, `creep` to each side, not over whole triangles.

Three are laid by where they are, and no triangle asks for them by its corners' height:
`dune` and `mud_flat` lie where the coast says (sand along the water and over the dunes behind
it, mud where a great river brought it), and `moor` where rivers combine on flat land.  A moor
has pools.
