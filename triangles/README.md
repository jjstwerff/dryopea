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
| `faces.json` | one way cliffs run through a triangle |
| `trunks.json` | one way great trees lie in a triangle |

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
on both sides of it meet.  ⚠ Trees will change this (`@X373`): a piece may hold several and
says where each would cross, and the side pairs them.  `probe/w0/trees.json` has pieces
in that form.

## Which biome wins

Where two biomes meet, the higher `rank` wins and reaches past its triangles by
`creep`, a part of a side (0 to 0.3), more in one place and less in another.  Every
rank is different, so one of two always wins.  `river_land` is laid along the
river's own curve, `creep` to each side, not over whole triangles.
