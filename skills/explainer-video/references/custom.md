# Writing a new animation from scratch

The library (references/catalog.md) covers a lot, but a video should never bend its idea to fit a helper.
When the picture in your head isn't there, build it: Manim is plain Python. This page is the toolkit.

## The loop: sketch, preview, use
1. Write a tiny test scene in $EX, e.g. `sketch.py` with `class Sketch(MovingCameraScene)` (no narration
   needed; `from explainer_lib import *` gives you manim, the colors and every helper).
2. `python3 preview.py sketch.py Sketch` renders it fast and writes `previews/Sketch.png`: a contact sheet of
   frames stamped with their times. Open it with Read and look. `--at 0.5 2 3.5` picks exact moments.
3. Fix and repeat (seconds each). When it looks right, move the code into the video's scene, landing its
   steps on bookmarks (`self.wait_until_bookmark`, or a `marks=` list like the library helpers use).
List what already exists first: `python3 -c "import explainer_lib as e; e.kit_index()"`.

## The five ways to make anything move
1. **Animate a property**: `self.play(mob.animate.shift(RIGHT).scale(1.5).set_color(KEY_COL))`.
   Chain methods; add `path_arc=PI/2` (via `mob.animate(path_arc=...)`) to move along an arc.
2. **A parameter everything depends on** (the most useful one): a `ValueTracker` plus objects built from it
   with `always_redraw`. Animate the tracker and everything follows: graphs, labels, angles, areas.
   ```python
   k = ValueTracker(1)
   curve = always_redraw(lambda: axes.plot(lambda x: np.sin(k.get_value() * x), color=A_COL))
   label = always_redraw(lambda: MathTex(f"k = {k.get_value():.1f}").to_corner(UR))
   self.add(curve, label); self.play(k.animate.set_value(3), run_time=2)
   ```
3. **Simulation over time**: an updater with `dt` (frame-rate independent): `mob.add_updater(lambda m, dt:
   m.rotate(dt * 0.5))`, then `self.wait(3)`; `mob.clear_updaters()` to stop. Physics, particles, orbits.
   An updater without `dt` depends on the frame rate: avoid it for motion.
4. **Morph one thing into another**: `Transform(a, b)`, `ReplacementTransform`, `TransformFromCopy` (a copy
   flies out of its source), `TransformMatchingTex` for formulas (`morph()`), `FadeTransform` for unrelated
   shapes, `mob.become(new)` inside updaters.
5. **A custom animation** when nothing else fits: subclass `Animation` and define what the object looks like
   at progress `alpha` (0 to 1).
   ```python
   class Grow(Animation):
       def interpolate_mobject(self, alpha):
           self.mobject.become(self.starting_mobject.copy().stretch(alpha + 1e-3, 1, about_edge=DOWN))
   ```
   Or without a class: `UpdateFromAlphaFunc(mob, lambda m, a: m.set_opacity(a))`.

## Building shapes
- Primitives: Circle, Square, Rectangle, RoundedRectangle, Polygon(*points), Line, Arrow, CurvedArrow, Arc,
  ArcBetweenPoints, Dot, Ellipse, Annulus, AnnularSector (slices), Star, RegularPolygon.
- Curves: `ParametricFunction(lambda t: [x(t), y(t), 0], t_range=[0, TAU])`, `axes.plot(f)`,
  `VMobject().set_points_smoothly(points)` (smooth through points), `.set_points_as_corners(points)` (straight).
- Combine: VGroup (vector shapes), Group (anything, incl. images); `arrange`, `arrange_in_grid`, `next_to`,
  `move_to`, `align_to`, `to_edge`, `to_corner`. Boolean shapes: Union, Intersection, Difference, Exclusion.
- Text: MathTex for formulas (color pieces with `ctex`), Tex for prose, Text for code-like or non-LaTeX text.
- Images the user provides: `ImageMobject("file.png").scale_to_fit_height(3)`; SVG files: `SVGMobject("f.svg")`.
- Layering: `set_z_index(n)` (higher is on top); labels above tokens above lines.

## Timing and feel
- `run_time` per animation; `rate_func`: smooth (default), linear (steady motion, simulations), there_and_back
  (a pulse), rush_into / rush_from, ease_in_out_back (overshoot), wiggle.
- Several at once: `self.play(a, b, c)`; staggered: `LaggedStart(*anims, lag_ratio=0.1)`; in sequence:
  `Succession(a, b)`; `AnimationGroup` to bundle.
- Keep single moves 0.5-2 s; hold the result while the narration explains it.

## Pitfalls (each one cost a render before)
- Frame: about 14.2 x 8 units; keep content within x in [-6.5, 6.5], y above -2.6 (subtitles below).
- `always_redraw` rebuilds every frame: keep what it builds small (no big Tex inside a tight loop if avoidable;
  a MathTex with a changing number is fine).
- Remove updaters (`clear_updaters()`) before fading or transforming an object that has them.
- A copy keeps the updaters of the original: `mob.copy().clear_updaters()` for a still copy.
- `set_opacity` changes stroke and fill: restoring with set_opacity(1) fills shapes that were outlines. To dim
  and undo, use `save_state()` + `Restore`, or `focus()` / `unfocus()`.
- MathTex pieces: isolate what you want to address (`substrings_to_isolate` or `{{ }}` / ctex keys), then
  `get_part_by_tex`.
- Randomness: always a fixed seed (`np.random.default_rng(1)`) so re-renders match.
- 3D: extend `Explainer3D`; flat labels with `self.add_fixed_in_frame_mobjects(t)`; surfaces render slowly,
  keep `resolution` around 16-24.
- Speed: a still frame renders about twice as fast as a moving one; simulations and redraws cost the most.

## A helper worth reusing
If the new animation is a general idea (not tied to this one video), write it as a function in the scene file
in the library's style: a docstring whose first line says what it shows and when to use it, arguments for
colors and sizes, `marks=` for bookmarks if it steps, and it returns what it created.
