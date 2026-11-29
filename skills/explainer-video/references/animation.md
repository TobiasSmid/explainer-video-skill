# Animations that feel alive (3b1b style, any subject)

Read this with references/helpers.md before writing a scene. The goal: the screen is never a slide. Things
are built, they move, they run, they change into each other, and the eye is always guided to what the
narration is about. Nothing here is tied to one subject.

## Principles
- **Show the process, not just the result.** If something happens over time (an algorithm runs, a machine
  reads input, a quantity grows, a reaction proceeds, events unfold, a proof goes case by case), let it
  happen on screen, step by step, landed on the words.
- **Make the current position obvious.** While stepping through anything, the viewer must see where we are
  right now: a ring or glow on the current state/node/box/cell (run_word, traverse, walk do this), the
  thing being read lit up, what is done greyed out, what is next still plain.
- **Transform, don't replace.** When one idea becomes the next, morph it (`morph()`, `Transform`,
  `ReplacementTransform`, `TransformFromCopy`, moving an object to its new place). FadeOut + FadeIn breaks the
  thread; use it between sections.
- **Build things up in front of the viewer.** Diagrams assemble piece by piece, formulas grow step by step.
- **Every narration beat changes something.** At least one meaningful change per beat, on its word
  (bookmarks).
- **Guide the eye.** `focus()` dims everything else; Indicate / Circumscribe / Flash / an arrow point at
  things; `zoom_to()` moves in for detail.
- **Live values.** Numbers and labels that update as things change (`live_number`, the pair label of
  `run_word`, `always_redraw` for anything that follows a moving object).
- **Let the viewer predict.** Ask "what happens next?" in the narration, hold ([pause 0.5]), then show it.
- **Success, failure, contrast.** Green flash for yes/correct, a shake and red for no/wrong; show a working
  case next to a failing one.

## Variety: a menu (rotate through it; never the same move beat after beat)
Entrances: `Write`, `Create`, `DrawBorderThenFill`, `GrowFromCenter`, `GrowFromPoint` (out of the thing it
comes from), `GrowArrow`, `FadeIn(shift=...)`, `SpinInFromNothing`, `LaggedStart(...)` cascades over a group,
`TransformFromCopy` (a copy flies out of where it comes from: "this term comes from here").
Emphasis: `Indicate`, `Circumscribe`, `Flash`, `Wiggle`, `ApplyWave`, `FocusOn`, `ShowPassingFlash` along a
line, a growing `Underline` or `Brace` with a label, a `SurroundingRectangle` that slides from one thing to
the next, a color change that spreads (`LaggedStart` of set_color).
Change: `morph()` / `TransformMatchingTex` for formulas, `Transform` between shapes, `ValueTracker` sweeps
(a parameter slides and everything follows), `always_redraw`, `Rotate`, `.animate.scale/shift`, swapping
places along arcs (`path_arc`, `swap()`), leaving a ghost copy at 30% opacity to compare before and after.
Camera: `zoom_to()` into a detail and back out, panning along a long object (a tape, a timeline).
Layout moves: split screen (two cases side by side), before/after, a running counter in a corner, a small
recap panel that collects the key facts as they are found.
Aim per video: at least 6 different kinds of moves, and a "running" sequence in every chapter that has
something to run.

## Patterns by kind of topic (examples, not limits)
- Anything that runs step by step (algorithms, machines, procedures, cycles): a living helper (`run_word`,
  `traverse`, `walk`, `swap`) with the current position highlighted and each step on its word.
- Functions, rates, change (calculus, physics, economics): `Axes` + `trace_point` with a `ValueTracker`
  sweep, `live_number` for the value, tangent lines, Riemann rectangles (`axes.get_riemann_rectangles`)
  that get thinner.
- Geometry and linear algebra: `NumberPlane` + `ApplyMatrix`, shapes that transform, vectors (`Arrow`) that
  add tip to tail.
- Probability and statistics: bars (`BarChart`) that grow as samples come in, dots dropping into bins, a
  live estimate converging.
- Graphs, trees, networks, dependencies: `node_graph` + `traverse` (BFS/DFS order, a path, spreading).
- Arrays, strings, tapes, stacks: `cells`, `swap`, `segments`, `Tape`, `Stack`.
- Formal languages / automata: `Machine` + `run_word` (lockstep runs for product constructions).
- Processes and causes (biology, chemistry, history, engineering): `flowchart` + `walk`, objects that move
  between boxes, a timeline (`numline`) with events dropping onto it.
- Proofs and arguments: one visual per case, built from the previous one, `focus()` on the case at hand, a
  checkmark (OK_COL) as each case is done.
- Comparisons: split screen, the same input through two methods, side by side.

## Cost
More motion renders slower (a still frame is about twice as fast as an animated one). Spend motion on the
moments that explain something, not on decoration.
