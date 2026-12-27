<!--
Copyright (c) 2026 Jurjen Stellingwerff
SPDX-License-Identifier: LGPL-3.0-or-later
-->

# Where the game is — the narrative

⚠ **Each plan's own `## Status` is the SOURCE OF TRUTH.**  This is the long
reading of what each recent plan shipped and the measurement it closed on,
kept out of [`CLAUDE.md`](../CLAUDE.md) because that file is loaded into every
session.  [`STATUS.md`](STATUS.md) is the one-line-per-phase table.

**Where the game is right now:** the simulation is complete enough to play a
seven-wave base to its end, and **the game is PLAYABLE AND VISIBLE** — `make
play SCRIPT=a-base-that-plays-its-list`, press **P**, and the map editor
becomes the game: the ground as
triangles, every entity as a part-tree, through an eased camera that follows
the vehicle, with the WALLET in the corner, ramping amber to red as it drains.  Press P again and the editor
comes back.  ⚠ The HUD is one number and `docs/DESIGN.md` § HUD says it should
be — no wave counter, no health bar, no minimap; everything else is diegetic.
⚠⚠ **`MAP=` and `SCRIPT=` are what give it a base to be.**  `make play
MAP=starter_01` opens one of the four maps in `maps/` (BACKLOG A2,
2026-08-27); `SCRIPT=<name>` opens any of the 55 `.keys` files in
`tests/scripts/` + `tests/gl/` as a live starting position, cut at its first
`tick` (`@X263`).  Bare `make play` opens the empty default slot.
⚠⚠ **AND A ROBOT ON THE MAP CAN GO SOMEWHERE FOR A REASON**
([`plans/30`](../plans/30-the-mob-routine/README.md) R1-R3 + Rc, complete
2026-08-28) — `Errand`'s five anchors, a role TABLE, a CLOSED-FORM cycle
that answers *where is it at time `t`* in one modulo, and a MOVER that
descends a field toward the anchor its BAG names.  ⚠⚠ **It is INERT and
that is deliberate**: no scenario has a routine, so `ROLE_NONE` is what
every `Enemy { … }` literal already means and the **920 gate measurements
did not move**.  ⚠⚠ **AND A ROUND HAS AN ENDING** (R4, `@X338`,
`@M076`): a gatherer takes rounds for a 120 s **shift** and then leaves
the roster **at its nest** — home is a LEG of the round, never a place a
finished mob walks to, and the departure sits at the **TOP** of the tick
because *what the player cannot see the gate cannot see either*.
⚠⚠ **AND SINCE R4b IT CAN END SOMEWHERE THE ROUND DOES NOT PASS**
(2026-08-29, `@X341`, `@M078`) — the world's commonest robot dumps in
one place and is serviced in another (`@X339`, `@X340`), so the working
legs repeat until the shift and then ONE **terminal leg** walks it to
the repair point.  ⚠⚠ **The turn is a THIRD VALUE OF THE BAG** and never
a second clock: the mover has no cycle and cannot know the period, but
*the first empty leg after the shift* IS `T = ceil(S / period) × period`.
⚠ And it is compared in **hexes, never in time** (`@M077`).
⚠⚠ **AND SINCE R5 A PLACE OWNS ITS MOBS AND ITS REACH IS A REGION YOU
CAN ASK ABOUT BEFORE ANYTHING MOVES** (2026-08-29, `@X342`, `@M079`,
`@M080`) — a `Poi`, a population that is a set of ROUTES rather than a
list of BODIES, and the BOUND, which is what turns *could this ever be
in this window?* from `N` queries into one.  ⚠⚠ **The claim is per-LEG
and the union is only the QUERY**: a union is SLACK, and against it a
radius one hex short, a terminal leg with no disc, an off-by-one rim and
**a sidestep that breaks `@FR-E-Non-Increasing`** all read green — four
of nine mutations, and the four that matter.  ⚠⚠ **And the probe chose
the fixture**: on an authored map the bound covers **1466 of 1467**
standable hexes, because a round that crosses its patch has legs as long
as the patch.
⚠⚠ **AND SINCE R6a A MOB NOBODY CAN SEE COSTS ONE INTEGER** (`@X343`,
`@M081`) — everything about it that CAN be a function of `t` is one, and
**only `slip` accumulates, because only a BODY can be pushed**.  ⚠ The
three tiers: CULL is per POI and is one `bound_meets` for a whole
population; EVALUATE and MATERIALISE are per mob.  ⚠⚠ **And the BANK is
the one nobody would think of** — a fresh body carries nothing where the
rule is part-way through a hex, so it releases its next hex late by
exactly `cycle_carry`, and at 1.5 hex/s that is always ZERO (`@M014`'s
class, a fifth instance).
⚠⚠ **AND SINCE R6b THE GAME MATERIALISES ITS OWN MOBS** (`@X344`,
`@M082`) — `WaveState.pois` carries the places, `PlayState.reach` carries
**one integer apiece**, and the tick's per-POI question is
`lat_distance(poi, player) <= reach + window`: one subtraction, no world
read, no round built.  ⚠⚠ **And two window sizes give one answer** —
identical where nothing can push a body, and differing by exactly `slip`
where something can, which is the pair `@X299` needed and the narrower
claim that survives it.  ⚠⚠ **Its mutations found all four survivors in
what the GATE could not see** (`@M082`), headed by ***a saving is not a
behaviour***: deleting the cull changed no position and made no extra
body, because the cull is work NOT DONE and only a COUNT can read it.
⚠⚠ **AND SINCE R7a A PLACE IS FOUR VERBS IN A `.keys` FILE** (`@X345`,
`@M083`, `@D009`) — `poi` / `route` / `mob` say what a PLACE issues and
`routine` says what one BODY holds, and neither is derivable from the
other once a tick has run.  ⚠ **A route ENLISTS its own population**, so
a file says *how many* and never *which ones*.  ⚠⚠ **All three defects came
from a GATE laid earlier and none was on the mutation list** — the FLAG
is a second fact (an ambient robot is `errand: true` with `ROLE_NONE`),
**`slip` is the one duration that may be NEGATIVE** while the authoring
door refuses one on purpose, and **R1's `src/` sweep caught both new
verbs comparing a role** because `errand_role_named` cannot say no.  ⚠⚠ **And the corpus has a base the game
populates itself**: `a-place-that-sends-robots` places no robot, and it
is the first fixture in which `slip` is VISIBLE.
⚠⚠ **AND SINCE R7b A HAULER TURNS FOR WHAT YOU LEFT** (`@X346`,
`@M084`) — `@FR-E-Built-Not-Seen` in code: a heap the player left on a
route is picked up and carried off, and the pair reads **230.0 against
200.0** of a 200-point wallet.  ⚠⚠ **The finding is the ACCOUNTING**: a
hex walked AWAY from the anchor costs **two** — the one it spent and the
one it owes — because a detour is paid both ways and the return leg is
indistinguishable from progress.  Then the rule and the body agree in
DISTANCE at every moment of it **with nothing remembered**, which is
what `@FR-E-Place-State` requires.  ⚠⚠ **And the BAG is not touched**:
the stolen heap is a `CarryObject` keyed on an identity that outlives a
body, so killing the thief gives it back.  ⚠ The negative control is in
the fixture's own opening half — the player in plain sight for thirty
ticks, and the robot on its rule's hex to the tick.
⚠⚠ **AND R8 CLOSED THE PLAN WITH A NUMBER** (`@M085`): a base landed
**ON** a robot road falls in **123** ticks against **269** beside one —
the same map, wall, waves and painted road, four coordinates apart, and
four haulers nobody sent at the player are worth more than the wave
itself.  ⚠⚠ **But the SWEEP is the finding**: the road is worth
196 / 146 / 10 / **0** ticks against waves of 2 / 3 / 5 / 8, because the
siege front is the wall's WIDTH (`@M020`) and a big enough wave
saturates it — ***the first version of that pair read 118 against 118
with four extra besiegers plainly on the map***.
⚠ **[`plans/30`](../plans/30-the-mob-routine/README.md) is COMPLETE.**

⚠⚠ **AND SINCE [`plans/31`](../plans/31-carryover/README.md) N1-N4 A BASE OPENS
WITH WHAT THE LAST ONE CARRIED** (2026-08-29, `@X347`, `@M086`) —
`ROADMAP.md` item **7**, and the thing `plans/28` says it made possible and
deliberately did not do: `manifest_of` had no reader outside its own test.
⚠⚠ **The field is spelled as the CARRY and never as the BUDGET**, because
[loft#914] takes an omitted field's default silently — a defaulted `budget`
opens every base ALREADY FALLEN, a defaulted `carried` reproduces the game
that shipped.  Third instance of that class after `wallet.spent` and
`play.digging`.  ⚠⚠ **Counting the re-assertion sites BEFORE writing any code
is what found the fourth**: three are in `wallet.loft` and the fourth is
`hud.loft::hud_ink_for`, which read the BASELINE for the wallet ramp's span
while clamping above it — a base opened with 200 carried would have sat at
the full colour from 400 points down to 200, **the ramp dead for half the run
on the one number the game shows**, and `tests/19_p7`'s exhaustive sweep of
every reachable colour would have stayed green because ***it sweeps the span
it is given***.  ⚠⚠ **Exactly one of the manifest's three columns crosses**
and each refusal is blocked on a thing with a NAME — the crew on an IDENTITY
(`@X290`) and a STATION, the stragglers on the same, the tops on a DEPOSIT.
⚠ **The ratio is applied once by construction**: `manifest_of` refuses to
convert, `manifest_opens` BUILDS a wallet rather than crediting one.
⚠⚠ **AND THE WAVE LIST CARRIES A COMPOSITION, IN JSON AND NOWHERE ELSE**
(2026-08-29, `@M089`, `@M090`) — `examples/waves.json` § `parts`, read by
`wave_schedule_new`; `waves.loft` holds **no copy**, and `wave_list_default`
is seven counts with nowhere to put a class.  ⚠⚠ **A WAVE IS DECIDED BY THE
WORST CLASS HOLDING A SLOT IN THE FRONT** — `@M020` cashed at the level of a
wave's contents: all-regular **452**, all-builder **452**, all-scout **671**,
all-miner **752**, all-harvester **never falls**, so **no composition can be
harder than all-regular**.  ⚠⚠ **And MORE BODIES MAKE A WAVE WEAKER** — the
counts plus extra scouts read **641** against the flat **452** — *a wave
cannot be strengthened by adding to it, only diluted*.  ⚠ `builder` is the
one class that joins for free (1.5 hex/s like a regular, and its 1.5x damage
buys nothing where the breach clock is saturated), so the shipped mix is
regular + builder at **452 against 452**.  ⚠ A richer mix is a **RATES**
problem, not a tuning one, and rates are balance — deferred to the economy.

⚠⚠ **AND THE CARRY COMPOUNDS** (`@M087`): **230.0 against 106.0** on the
same base, crew, wave and tower sites **with the same 100 points left when
the ferry ends** — a hundred points spent on two more towers came back as a
hundred and twenty-four, which is what makes `DESIGN.md` § 14's *sequence of
bases* a RUN rather than a list.  ⚠⚠ **The first version of that pair read
198 against 198**, both "fallen" on the tick the ferry ended with twice the
towers on the map: `fall` plays until `wallet_broke`, and **the wallet is
what BUYS towers as well as what enemies drain**, so a base that spends its
budget on defence is broke before a robot arrives (`@X292` in a fixture).
⚠⚠ **And the SWEEP is the finding** — the carry is worth **+124 points** at
the authored wave, **the difference between standing and falling** from 26
robots to 50, **+11 ticks** past 115 and then nothing, because both columns
flatten once the wave saturates the siege front (`@M020`, `@M085`'s reading
with a new subject).  ⚠ It also buys **four beacons where the first base
bought two** (`@M086`), so `@M065`'s landing exclusion moves with the wallet.
⚠ [`plans/31`](../plans/31-carryover/README.md) is COMPLETE.

⚠⚠ **AND SINCE [`plans/32`](../plans/32-the-landing/README.md) WHERE THE BASE
GOES IS A DECISION AND NOT AN AUTHORED FACT** (2026-08-29, `@M091`) —
`ROADMAP.md` item **6**, and the step § THE SESSION IS THE GAP NOW put first
because `plans/31` made a run possible and **nothing in the game could reach
it**.  `land <q> <r> [seed]` is a `.keys` verb, and `landing_of` is a pure
function of the world, the pick and the seed.  ⚠⚠ **A landing MOVES the
authored core rather than creating one**, which is the load-bearing choice:
`map_fault` validates a map AGAINST its core, so a map stays valid as
authored and **a map cannot be checked against a pick nobody has made yet**.
⚠⚠ **Three of `DESIGN.md` § 15's eight steps needed NO CODE and saying so was
half the plan** — the core's six faces do not exist (`@X294`), close-spawn
silencing has read the core's CURRENT hex since plan 16, and step 8's wallet
shipped as `wallet_carrying`.  ⚠ **Random is a HASH OF POSITION**
(`@FR-W-Position-Hash`, given its **first code** here by a plan that is not
worldgen's): dryopea has no RNG and this plan introduced none.
⚠⚠ **BOTH OF THE PLAN'S OWN DEFECTS WERE ONE RULE WRITTEN TWICE.**  L0's
probe restated `landing_ground_ok` with a disc of ONE where the real door
needs THREE, reporting 210 / 395 / 196 landable hexes against a truth of
**80 / 159 / 71** — *two implementations of one rule is a defect with a
delay* — and L1's search bound was derived cleanly from
`LANDING_PICK_EDGE_BUFFER` but measured from the **hashed start**, itself 3
hexes out, so 3 + 5 = 8 reached past the very buffer the derivation rested
on.  ⚠ Only **14-30 %** of an authored map takes a landing, dominated by the
CLEARANCE and not the spawn rule, and `crossroads_02` loses nothing only
because its two markers sit at opposite ends — **so the content rule is
*spawns at opposite ends***.
⚠⚠ **AND IT CLOSED ON A PROBLEM RATHER THAN A NUMBER** (`@M091`): the pick is
worth **58 ticks** across the band it can be made in, and holding the pick
while sweeping only the SEED is worth **59**.  ***The dice are worth as much
as the decision***, so `@X317`'s *land in the OVERLAP, because the overlap is
what makes a choice exist* cannot be felt through this landing, and
`DESIGN.md` § What kind of game this is' *the player cannot lean back* is a
decision the dice can match.  ⚠ The cause is § 15 step 6's **random
direction** for the free starter tower, not the touchdown — a hashed bearing
puts the base's only defence anywhere on a ring twenty hexes across.
⚠⚠ **Pointing it at the nearest LIVE SPAWN is a one-line change and
contradicts § 15 as written**, so it is left OPEN as the owner's ruling.
⚠ [`plans/32`](../plans/32-the-landing/README.md) is COMPLETE, and the map
selection / planet view half of item 6 is still [`plans/04`](../plans/04-map-library/README.md).

⚠⚠ **AND A SORTIE IS PRICED, WITH NO CODE WRITTEN** (2026-08-30, `@M092`) —
[`docs/EXPLORATION.md`](EXPLORATION.md) § The order of work **phase 1**,
which that page put first precisely because *it can falsify the whole thing
cheaply*.  One base, one ramping wave list, one stranded crew member authored on
the road to the spawn marker, and the ONLY difference between three files is
when the player picks them up: **248 never fetched, 322 taken in passing, 364
fetched at wave three**.  ⚠⚠ **So a sortie PAYS — +74 and +116 against a base
that lives 248 — and the falsifier does not fire.**  ⚠⚠ **But the two are in
the WRONG ORDER and that is the finding**: `@X024` says *a find's value collapses
once you are busy*, and a stranded crew member is a **BODY rather than a
structure**, so it is ***spent by being used*** — and it buys the extra with
**HALF THE LIFE**: ~80 ticks alive for +74 delivered at tick 21, ~40 ticks alive
for +116 delivered at 181, because ***what a body is worth is the PRESSURE it
stands against and not the time it stands***.  ⚠ The sharper
rule the design wanted: **a find decays with lateness only to the extent that
what it buys is PERMANENT.**  ⚠⚠ **And four of eight swept fetch ticks
FAILED** — the player is killed carrying the wreck and `vehicle_respawn` clears
the carry — so the late fetch's price is a **RISK, not a discount**, and tick 141
works only because it is a gap between waves.  ⚠⚠ **The BUILD half of `@X024`
is UNMEASURABLE today**, because `@X022`'s recon window is free and unlimited: a
second builder before wave 1 saves the player's wall-clock and not one game-tick.
**That makes the permit ([`plans/ROADMAP.md`](../plans/ROADMAP.md) item 8) the
missing INCENTIVE rather than a follow-on** — 9 before 8 for the CONTENT, 8 for
the reason to go NOW.  ⚠⚠ **And the control is NOT a ceiling**: the same crew
member GIVEN at tick zero — no wreck, no trip, no recovery — reads **327**, so
the late fetch beats the free version by 37 ticks.  ***A body given early is a
body spent early.***  ⚠ The generic control came FIRST and condemned a base: a
ONE-front version read the same wallet to the decimal with the find, without it,
and with a second crew member from tick zero (`@M020`'s saturation, new
subject).

⚠⚠ **AND THE LAYOUT IS WORTH SOMETHING, ALSO WITH NO CODE WRITTEN** (2026-08-30,
`@M093`) — [`docs/EXPLORATION.md`](EXPLORATION.md) § The order of work
**phase 2**, `PROGRESSION.md` § P7 and `BACKLOG.md` E2, and the opening probe of
[`plans/33`](../plans/33-exploration-finds/README.md).  Four `.keys` files, one
base, eight wall hexes, two crew and two spawn markers at ±24 held identical —
two towers in the first pair, none in the second; only how far from the core the
defence sits moves.
⚠⚠ **170 tight against 207 wide — the racing line is REAL, +37 ticks and
+22 %** — so `@X019`'s *the base layout is the exam* has a number under it and
§ X2b's *the sortie's product is a BUILD DECISION* is answered.
⚠⚠ **But the NULL is the finding**: the same nine hexes of outward displacement,
eight wall hexes and both crew with them, is worth **0.0 — 102 against 102, to
the tick** — once nothing on the map shoots.  ***What a layout is worth is not
where the WALL is; it is how far from the core the FIGHT happens, and a base
with nothing that shoots has no such distance to sell.***  ⚠ Which is
`plans/12` B7's *a gate buys nothing* one level up: **a defence that does not
kill cannot be positioned well.**
⚠⚠ **And the towers were never the variable** — all four cells burn **all 30
shots each**, so the sixty shots are identical and only their geometry moved,
which is `@M025`'s hazard sidestepped by READING the instrument (`shots` counts
shots FIRED, and 30 is a spent magazine rather than a full one).  ⚠ The swept
2×2 separates the halves and they are ADDITIVE: front ±5 / towers ±13 and front
±14 / towers ±4 **both read 187**.
⚠⚠ **The construction is what makes it readable**: the spawn markers at ±24 and
the core at (0, 0) put the total walk at **24 hexes in every file**, so moving
the front outward shortens the approach to it by exactly what it lengthens the
walk behind it — ***a pair that did not null that would be measuring the ROAD
and calling it the layout***, and the no-tower pair is what proves the
cancellation exact.  ⚠ What is still NOT measured is § P7's other half: a
compact base being cheaper to SERVICE needs a crew that shuttles, and no
scenario varies one.
⚠⚠ **AND THE SWEPT FACTORIAL FOUND SOMETHING BIGGER THAN THE LAYOUT**
(`@M094`) — deleting the walls and the towers in turn over the same two bases
reads **neither 95 / 95, wall only 102 / 102, towers only 250 / 324, wall AND
towers 170 / 207**.  ⚠⚠ **A WALL STANDING IN FRONT OF A TOWER COSTS MORE THAN IT
BUYS**: the eight wall hexes are worth **+7** alone, the two towers **+155 and
+229** alone, and adding the wall to a towered base takes **80 and 117 ticks**
back off it.  ⚠⚠ **`plans/12` B7 saw the shape and its DEAD RAMP is falsified
here** — a `pile` sweep of thirteen hexes along the approach, the wall's own
outside face included, reads **0.0 at every one**.  ⚠ The leading hypothesis is
SIGHT (`tower_sees` walks a line and a wall blocks it) and it is **not gated**;
the decisive probe is named rather than run.  ⚠ It does not contradict `@M050`'s
+44 for a wall: **the wall's SIGN depends on whether something that shoots
stands behind it.**  ⚠ And the layout null survives it — **0 in BOTH tower-free
rows.**

⚠⚠ **AND THE SITE COUNT, TAKEN BEFORE ANY CODE, MOVED THE PLAN'S DESIGN**:
`EXPLORATION.md` § X4 says a find is *one marker row and one cargo row*, and a
**CARGO** kind is ~5 sites where a **MARKER** kind is **~96 files** — 70 `.keys`
(266 `do cycle_kind` presses) and 23 `.loft`.  ⚠ `CLAUDE.md`'s own *"the cycle
grows in 47 places"* is STALE by the corpus doubling, which is `@M044`'s rule
with a new instrument.  ⚠ So `plans/33` buys the cargo row and defers the
marker row to [`plans/04`](../plans/04-map-library/README.md)'s content half —
`@M092`'s fixtures authored a find with `object <q> <r> wreck …` and needed no
marker at all.

⚠⚠ **AND SINCE [`plans/33`](../plans/33-exploration-finds/README.md) E1 A FIND IS
A CARGO ROW AND ANYTHING ON THE GROUND CAN BE SEEN** (2026-08-30, `@X349`) —
`object <q> <r> find <points> <owner>` is a `.keys` verb and delivering one at
the core credits the wallet by exactly `<points>`.  ⚠⚠ **`subj` IS THE POINTS,
and the TRIPWIRE is written into the constant rather than left to be
discovered**: the day a find yields something that is not points — the DISH
(`@X348`) — `subj` holds two facts and must SAY so, as a `find_pack` beside
`errand_load_pack`.  ⚠ Points because `plans/31`'s wallet already turns them
into towers and the compounding is MEASURED (`@M087`), so **E2 sweeps a number
rather than rebuilding a mechanism** — and the wallet had no income outside
salvage until this.
⚠⚠ **AND THE VISIBILITY QUESTION IS WHAT DECIDED THE MARKER ROW**:
`entity_view.loft` is *the ROSTER, as triangles* and a `CarryObject` was never
in it, so **a beacon set down and a tower top on the ground were INVISIBLE** —
`@M092`'s wreck drew only because the downed crew member is still a roster
body.  One catalogue row and one walk fixes all three at once, against ~96
files for a marker kind.  ⚠⚠ **The walk filters on `CARGO_GONE` and nothing
else, and that is the invariant rather than a shortcut**: *on the ground* is a
VALUE of `owner`, so a renderer asking `owner == BLOCKER_NONE` would be a
SECOND rule about where cargo lives — drawing every record that is not
consumed makes the frame's count and `cargo_count` the same number BY
CONSTRUCTION, and the mutation fails at the one state that separates them.
⚠ It also finishes `DESIGN.md` § Carry visibility, which was half built: the
canopy already said LOADED, the object itself was not there.
⚠ **ONE drawn class for all five cargo kinds**, because nothing the player can
DO about a thing on the ground differs by kind.
⚠⚠ **And the colour nearly repeated `@M043`** — `PROXY_ART.md`'s gold
`#ffd000` sits **256** squared-RGB from the wallet ramp's amber where the
lane's floor is 3000, so the entity colour is PEACH: ***the warm lane belongs
to the wallet.***

⚠⚠ **AND E2 PAID THE OTHER HALF OF `@M092`'S RULE AND FOUND A THIRD SIGN**
(2026-08-30, `@M095`) — one base, a hundred-point find at (14, 0):
**209 never cashed, 239 cashed in passing, 245 cashed at tick 100**, and
**swept across seven late fetch ticks it is FLAT** (+37 / +35 / +36 / +36 /
+23 / +30 / +45, no trend).  ⚠⚠ Where `@M092`'s find was a **BODY** and got
BETTER late (+74 → +116, *spent by being used*), a hundred points is spent by
nothing — ***what decays is the find, never the opportunity***.  ⚠ And the
+30 READS as arithmetic — every column reports 5 enemies ALIVE at the fall and
five nibblers at 1.0 point/s over a 2/3 s tick is 100 / 3.33 ≈ 30 ticks — which
is what makes the flatness a claim rather than a coincidence.  ⚠⚠ **A
CONSISTENCY reading and not a derivation**: what is observed is five ALIVE, and
`nibble_in_reach` counts only those within one hex of the core.
⚠⚠ **BUT THE FOURTH COLUMN IS THE FINDING: THE SAME HUNDRED POINTS AS A TOWER
READS 199 — MINUS TEN.**  ⚠ Not because it does not shoot: at tick 150 it has
fired **30 shots, a spent magazine**, while its base holds **73.3 points
against 106.0**.  ***It is poorer, not weaker.***  ⚠⚠ **Upkeep is paid in the
currency of INCOME** — salvage is the wallet's only income and `wallet_broke`
ends the run, so the crew member repairing a black tower is the crew member
who was clearing bodies for points (`plans/17` T3 with a price on it).  ⚠⚠
**And MORE HANDS MAKE IT WORSE**: −37, −91, −96 at one, two and three free
crew, because every extra pair is one more the tower can capture.  ⚠⚠ **`plans/12` B7's DEAD RAMP is NOT the
reason** — a `pile` sweep of thirteen approach hexes reads 0.0 at twelve and
1.5 m at the thirteenth, eight hexes OUTSIDE the wall — and nor is the crew
being diverted to build: a beacon planted but never raised reads **209,
identical to never fetching**.  ⚠⚠ **That probe's open item was twice explained WRONG and is corrected**
(2026-08-30): it is neither `job_pick` taking a nearer job nor an order
suppressing work.  **Work is done by BEING somewhere** — `helper_build` and
`helper_salvage` run for every crew member every tick on whatever is in reach
of the hex they stand on, while `wave_assign` / `job_pick` decide only where
somebody WALKS.  ⚠ Why that tower was not raised is **unknown and unprobed**;
what is banked is that *navigation and work are two systems, and a failure in
one reads exactly like a failure in the other*.

⚠⚠ **AND SINCE E3 TAKING A FIND OPENS A SPAWN SOURCE — WHICH IS WORTH +31 TO
THE PLAYER** (2026-08-30, `@X350`, `@M096`).  `EXPLORATION.md` § X5 in code:
`wave_taken` plants a spawn MARKER on the hex the find lay on, and `spawn_wave`
already round-robins across the active ones — **no spawner, no counter, no
second schedule**, so a find never makes a wave BIGGER.  ⚠ It is the mirror of
`wave_arrived`, one site each on the two verbs a player presses.
⚠⚠ **AND IT MEASURES BACKWARDS**: **209** with two spawn markers, **240** with
a third on the side the tower is on, **211** with a third on the side it is
not.  ⚠⚠ **The west control is what makes it a rule** — it is not generic
dilution, it is a third of every wave arriving ten hexes closer *to the gun*:
***a new spawn source is worth something only where something can shoot at
it***, which is E0's null (`@M093`) with a new subject.  ⚠⚠ **So § X5 needs a
RULING and not a tune**: opening a fight means ADDING bodies — a change to what
`spawn_wave` is called *with* — and that contradicts its own *"mechanically
this is free"*.  Left OPEN, the way `plans/32` left the starter tower's bearing.
⚠ **Three refusals**: `CARGO_FIND` only (a WRECK is the rescue the design asks
for), nothing inside `SPAWN_DISABLE_RADIUS` (an inert marker would make that hex
unbuildable for ever, because `wave_drop` asks `has_marker`), and never over a
marker already there (the core is one).
⚠⚠ **And the hex is the FIND's and never the CARRIER's** — the case **five of
six mutations could not see**, because reach is one and every fixture parked the
player ON the find.  `@M075`'s hazard by name.

⚠⚠ **AND THE CREW WORK ON THEIR OWN** ([`plans/29`](../plans/29-the-crews-own-work/README.md),
complete 2026-08-28) — a crew member nobody has told anything takes the
nearest of four jobs **inside their own senses** (3 hexes untrained), and
press **G** beside one to narrow them to a single job they will then hunt
across the whole map.  ⚠⚠ **The pillar comes out intact as arithmetic**:
the default is worth **+44** ticks where the work is near and 0 where it
is not; one order is worth **+34** where it is far and 0 where it is near
(`@M069`, `@M070`).  ⚠ `helper_drive` is an ORDER the search does not
overrule (`@X296`), which is how a `.keys` fixture says *stay*.

⚠⚠ **THE PLAYER CAN BUILD** ([`plans/27`](../plans/27-building/README.md),
complete 2026-08-27) — `ROADMAP.md` § The critical path item **3** is closed.
Press **Q** and every hex you drive over is ordered as a wall your crew raise
(**+44 ticks on a base that otherwise falls at 130**, `@M050`); press **E** at
the core and 100 of the opening 200 points becomes a tower beacon to carry out
and plant (`@M051` — the first thing the wallet has ever bought).  ⚠ Still
unbuilt and deliberately out of scope: **helper orders**, the 8-walls wave
trigger, bridges, and `@X252`'s *directed* helpers.  ⚠ The next item on the
critical path is **4, the SCRAMBLE**.

## The gates table's long rows

The two rows of `CLAUDE.md` § The three gates that carried a history:

| gate | command | today |
|---|---|---|
| ⚠ decision tags | `scripts/tags.sh` — inside `test.sh` | **446 defined, 442 cited, all resolve** (`@X325`).  A dangling `@X` reads as authoritative and answers nothing |
| ⚠⚠ formal rules | `scripts/rules.sh` — inside `test.sh` | **49 defined, 30 ENFORCED in 156 code sites** (`@X327`).  ⚠⚠ **The `M-*` family went 6 covered → 10 by EVALUATION, and 2 of 6 would have been MIS-CITED** — `@FR-M-Waterline` had TWO implementations (`hex_ground` and `hex_surface_index` restated the threshold line for line, and the second one SAID SO in a comment), and `@FR-M-Besiege` is worded in `can_stand` + `can_climb` where `enemy_target` asks `can_step`.  ⚠ `@FR-M-One-AI` is **not citable at a site at all** — *no second mover exists* is a claim about ABSENCE and wants `@X333`'s `src/` sweep test.  ⚠⚠ **`--review` cannot answer this question**: it reports only rules with MORE THAN ONE site, and an uncovered rule has none.  ⚠⚠ **This read 49 until 2026-08-29 and the extra one was a GHOST**: `docs/FORMAL.md`'s worked example showing *where a rule is DEFINED* is a fenced line at exactly two spaces, so **the document teaching the registry was silently adding to it** — and the phantom RESOLVED, so the gate could never go red.  ⚠ `<!--norule-->` existed for the CITATION half of that hazard and the DEFINITION half never got it.  ⚠⚠ **And the fix produced its own false positive immediately**: a file is classified by its EXTENSION, so the checker's own `.sh` comment naming the rule counted as an ENFORCING site — ***prose about a rule that lives outside `docs/` reads as enforcement***.  ⚠⚠ **`plans/32` moved it by FOUR while defining THREE**, and the fourth is the interesting one: `@FR-W-Position-Hash` was a WORLDGEN rule with no code anywhere, and the LANDING gave it its first — *a rule earns code from whichever plan first needs it, not from the plan that wrote it*.  ⚠⚠ **And the gate caught a citation broken by a LINE WRAP** — a rule name hyphenated across two lines of a doc reads as a dangling tag naming a rule that does not exist, which is `@X325`'s whole point one family over.  ⚠ **Never let a `@FR-`/`@X`/`@M` tag straddle a line break**; reflow the line instead.  ⚠ `plans/31` added `@FR-R-Carry-Once` and `@FR-R-Opening` and gave both code the same day, which is the order `@X328` asks for.  ⚠ It moved at `plans/30` R5 because `src/poi.loft` gave `@FR-E-Poi-Owns` and `@FR-E-Place-State` their first code at all — never because citations were sprinkled (`@X328`).  ⚠⚠ **This read 89 until 2026-08-29 and the tree measured 93 before R7a touched it** — the number aged against a tree that moved, which is `@M044`'s class one instrument over: **re-measure before quoting a delta**.  R7a's own contribution is **three**.  ⚠ Resolution GATES; coverage only REPORTS.  ⚠⚠ A doc reference is **not** an enforcing site (`@X330`).  ⚠ `plans/33` E1 added `@FR-C-Ledger-Drawn` and gave it code the same day, which is `@X328`'s order again — and it is a rule the DESIGN section it belongs to had only half stated: `DESIGN.md` § Carry visibility said *carried* and said nothing about the ground, so a beacon set down was drawn by nothing and **nothing was wrong** |
