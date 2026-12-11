# Tower statics: tipping, sliding and the landing pad

The method and findings, with a notebook for each calculation so you can follow along
and change the numbers: [strut section](01-strut-section.ipynb),
[tipping](02-tipping.ipynb), [sliding](03-sliding.ipynb) and
[landing pad](04-landing-pad.ipynb). The notebooks run the code in `src/swim_bench/`
each time the site is built. Geometry and dimensions are the tower in the
[bill of materials](../build/tower.md), draft 1, the same numbers as the
[3D model](../design/model.md). Units
are inches and pounds-force. x points from the tower to the bench, y up, z sideways, and
the post's centreline is x = z = 0.

## Findings so far (2026-12-10, draft 2 of the tower)

1. **It can't tip over in normal use.** For the pulls in the results grid (carriage at
   12–36″, paddle up to 20° above or below the exit pulley and 25° to either side), the
   worst safety factor is 1.20 even with the frame's own weight ignored, so no pull can
   tip it. That case is the carriage at its top (36″), with the paddle 20° above the exit
   pulley and swung 25° outward. At realistic pulls (25–50 lb) the factor is 1.85 or
   more, and 3–10 for most cases. Widening the search to 30° up and 30° out finds one
   direction that could tip it, from the lowest carriage setting, and it needs over
   2,000 lb at the hand. The reason is the 2:1 rig. Whatever the hand pulls forward, the
   two stack-side segments pull down about 1.7 times as hard, 46″ behind the front feet.
2. **Sliding is the real limit, and it sets the feet.** Bare steel on a smooth garage
   floor (μ ≈ 0.3–0.4) would slide under a hard pull: 50 lb needs μ up to 0.39. Put
   rubber under every floor contact. Rubber on concrete gives about μ ≈ 0.6–0.8, which
   covers every case at realistic loads, and all but the pulled-upward cases even in the
   infinite-pull limit (0.71).
3. **The landing, not tipping, is the structural problem.** Without a foot under it, the
   stack would land on 28″ of unsupported fore-aft rail, which can take about 620 lb
   there. A stiff 3/4″ rubber mat makes even a controlled set-down peak at 800–1,500 lb,
   and a stack dropped from the top of a stroke peaks at 4,000–8,000 lb, enough to bend
   the rail. So the build has a soft foam pad for set-downs and noise, and a third foot
   directly under the stack for drops (below).

## Free body and forces

The free body is the frame with all of the line inside it. Cutting the line where it
leaves the frame gives three forces for one hand's line:

| Cut | Force on the frame | Where |
|---|---|---|
| Line to the paddle | T, toward the paddle | where it leaves the exit pulley |
| Line down to the floating pulley | η³T, down | under the rear-top pulley |
| Line up to the dead end | η⁴T, down | the dead-end eye bolt |

Here T is the hand's pull and η = 0.95 is each sheave's efficiency: three sheaves to the
floating pulley, four to the dead end. Leaving out the stack's weight while it rests on
the rail is the conservative choice. Whatever the stack is doing, the frame carries at
least the line forces. The frame's own weight (56 lb, computed from the strut section
plus estimated hardware) acts at its centre of mass.

## Tipping

The floor contacts are the cross rail and the three feet. Their convex hull (in plan) is
the base. For each edge of the hull, every force's moment about that edge is either
overturning or stabilizing:

  m = ((r − p₁) × F) · ê

Here p₁ is a point on the edge and ê is the edge's direction, oriented so that a weight
inside the base gives m < 0. The safety factor is the stabilizing sum over the
overturning sum. The tests check this against a hand calculation for a box, and against
the closed form for a level pull about the front feet:

  FS∞ = (η³ + η⁴)(x_front − x_stack) / y_line = 1.672 × 46.0 / y_line

Here y_line is the height where the line leaves the exit pulley. Every line force scales
with T, but the frame's weight doesn't. So FS falls as T grows, toward the limit with the
frame's weight dropped (the "∞" column), and the frame's weight only adds margin.

Not yet covered: both hands pulling at once (only the further hand's line carries the
stack, so this is no worse than one hand), someone leaning on or hanging from the head
arm, and the line snapping.

## Sliding

The base slides when the horizontal force beats friction on the vertical load:

  μ_needed = |F_horizontal| / (W_frame + (η³ + η⁴)T − T sin θ)

Here θ is the paddle's elevation. As T grows this tends to cos θ / (η³ + η⁴ − sin θ),
which is 0.60 for a level pull. Rubber feet are enough. The bolted-down or wall-tied
option in the [assembly guide](../build/assembly.md) removes the question.

## Landing

The pad is a linear spring of stiffness k under the moving weight W (plates, pin, yoke
and floating pulleys) landing from an equivalent drop height h. Energy balance at the
deepest compression d:

  W(h + d) = ½kd²  →  F_peak = W(1 + √(1 + 2hk/W))

A controlled set-down at 20 in/s is the same as a 0.5″ drop. A stack let go at the top of
a stroke falls 15.5″. The rail is simply supported over 28″, between the cross rail
(x = 0) and the rear foot (x = −28), if there's no foot under the stack. Its allowable point load at the stack is
M_allow · L / (a b), where M_allow is first yield (33 ksi) over the ASD factor of 1.67,
times the section modulus. The section is computed from the profile and is within 4% of
the Unistrut P1000 catalogue.

**What the pad needs to be.** For controlled set-downs, any pad softer than a few
thousand lb/in keeps the rail safe. Closed-cell foam (EVA or polyethylene) does that and
also kills the noise. A thin, hard rubber mat does neither. For a dropped stack, no
reasonable pad is soft enough on its own: 50 lb would need about 3″ of travel at about
200 lb/in. Two fixes:

- **A foot directly under the stack** (a 6″ strut offcut, from the spare): the landing
  load then goes straight into the floor instead of bending the rail. That's the
  cheapest fix, and the one the build uses. Still to check: the channel's local crushing
  over the foot.
- **Or land the stack on the floor**, clear of the base. Moving to two stacks might
  make this natural.

The build's pad is a 4″ EVA foam yoga block glued to a plywood plate on the rail. EVA
blocks are soft enough by a wide margin for set-downs; squeeze-test yours to be sure.

**Measuring a pad's k.** Put the pad on a bathroom scale and press down on a block the
size of the pin's flange (about 4.6″ across). Read the force at two depths, measured
with a ruler. k is the change in force divided by the change in depth.
