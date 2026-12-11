# Design notes

Running notes, newest decisions first. Each one names what it rules out.

- **2026-12-10: tower draft 2 and an [assembly guide](../build/assembly.md).** Writing the
  guide showed that draft 1's joints bolted brackets to strut sides, which are solid on
  half-slot strut, and that its carriage couldn't slide. Draft 2 bolts every joint to an
  open face or a slotted back. Only four holes are drilled, at the base of the post. To
  get there:
    - the crossbars sit on top of the head arm, and the post is 3-1/4″ shorter, so the
      pulleys stay at the same height;
    - the carriage clamps to the post's open face with one bolt;
    - the feet move to the slots at ±28″, and a third foot sits under the stack;
    - the brackets go from 12 to 6.
  It also adopts the calculations' recommendations: rubber under the feet, a foam yoga
  block on a plywood plate as the landing pad, and the third foot.

- **2026-12-10: a project site.** The drawings, 3D model, bill of materials and the
  force calculations (as notebooks you can run) live here, built from the repository.
- **2026-12-10: first force calculations** ([calculations](../calculations/index.md)).
  The tower can't tip in normal use: the 2:1 stack-side line forces hold it down harder
  the harder you pull. Sliding sets the feet, which need rubber under every floor
  contact. The landing is the structural problem. Set-downs need a soft pad (foam, not a
  thin rubber mat), and a dropped stack needs a foot directly under the stack so the
  rail isn't bent. Not decided yet: one stack per hand for a later version, which would
  change the base and might land the stacks on the floor.
- **2026-12-10: tower first, one plate stack, a separate line per hand.** Each line runs
  at 2:1 to its own floating pulley, and both pulleys hang from one yoke on the loading
  pin. Whichever hand is further through its pull carries the stack, and the other
  line goes slack rather than dragging that arm forward. This rules out one line
  looping through a single pulley shared by both hands, and also two separate stacks
  for now. Known cost: the idle line's slack can make a catch start loose (a light
  bungee take-up on each line is the fix to try), and a two-handed pull loads only one
  line.
- **2026-12-10: first [drawings](drawings.md).** Side view, bench end view (axle vs.
  rockers), paddle and bridle, and the tower. They show the proposed bench defaults
  (rockers, fixed face cradle), which aren't decided yet.
- **2026-12-10: garage dryland, not pool deck.** The first bill of materials (a
  water-bucket tripod with a 6:1 block and tackle for 12 yd pool sprints) is retired.
  A stroke is about 0.6–0.9 m of hand travel, so tower height no longer limits anything.

## Open questions

- Where the bench's roll axis sits (an axle under the deck, or a virtual axis at the
  spine through curved rockers), and whether the face cradle rolls with the body or
  stays fixed.
- Height of the cable's exit point relative to the bench top.
- Paddle material and how the three bridle legs are adjusted.
- One stack per hand, in a later version?
- Landing pad material, chosen by squeeze-testing candidates (see the
  [landing pad notebook](../calculations/04-landing-pad.ipynb)).
