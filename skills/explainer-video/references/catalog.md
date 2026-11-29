# Catalog: what to show, and what to use for it

Everything below comes in with `from explainer_lib import *`. The library (scripts/kit/, one module per area)
is a fast, tested starting point, not a limit: Manim is just Python, so when nothing here fits the idea,
write the animation from scratch in the scene file (shapes, updaters, ValueTrackers, custom Animation
classes). If it would be useful again, add it to the right kit module (same style: a docstring with a usage
line), test it in a short render, and publish it (references/publishing.md).

Read references/animation.md for the principles (show the process, highlight where we are, transform
instead of replace, variety). Signatures are in each function's docstring: `python3 -c "import explainer_lib
as e; help(e.riemann)"`.

## By what you want to show (any subject)
| You want to show... | Use |
|---|---|
| a definition / key term | `term_card(term, lines)` |
| facts collecting as the video goes | `RecapPanel("So far")` + `.add_fact(self, tex)` |
| a list revealed point by point | `bullets(items)` + `reveal(self, rows, marks)` |
| cases / requirements being checked off | `Checklist(items)` + `.tick(self, i, ok)` |
| "look at this part" | `callout(target, text)` + `show_callout`, `focus(self, thing)`, Indicate, Circumscribe |
| key words in a sentence | `key_text(text, {"word": color})` + `emphasize(self, t, "word")` |
| two things compared | `split_screen("A", "B")` -> frame, left_center, right_center |
| typed text, a command, a message | `typewriter(self, text)` |
| a quotation | `quote_card(text, who)` |
| a quantity changing | `ValueTracker` + `live_number(v, "x =")`, `always_redraw` |
| something running step by step | `run_word` (machines), `traverse` (graphs), `walk` (flowcharts, cycles), `swap` (arrays), `CodeTrace.go` (code), `fill_table` (tables) |
| a process or chain of causes | `flowchart(steps)` / `cycle(steps)` + `walk(self, chart)` |
| events in time | `timeline(events, start, end)` + `drop_events` |
| a structure (tree, network, hierarchy) | `node_graph(..., layout="tree")` + `traverse` |
| parts of a whole | `pie(n, k)`, `fraction_bar(n, k)`, `pie_chart(values, labels)`, `area_model` |
| amounts per category, changing | `bars(values, labels)` + `set_bars(self, chart, new)` |
| a trend over time | `line_chart(axes, xs, ys)` |
| chance / frequency | `population(n)` + `mark`, `coins` + `flip_coins`, `drop_samples`, `prob_tree` + `grow_tree` |
| 3D shape or a surface | `Explainer3D` scene + `surface(axes, f)` + `turn_camera(self)` |

## By subject (examples, not limits)
**Calculus / analysis:** `riemann` (rectangles get thinner), `area_between` (area follows trackers),
`secant_to_tangent` (derivative as a limit), `approximations` (Taylor/Fourier partial sums morphing),
`slope_field` (ODEs), `trace_point` (dot riding a graph, tangent), `fourier_coeffs` + `epicycles` (drawing
any shape with rotating circles).
**Algebra / arithmetic / geometry:** `number_hops` (steps on a number line), `area_model` ((a + b)^2,
multiplication), `pie`, `fraction_bar`, `unit_circle` (sin and cos live), `triangle` (labeled corners and
sides), `morph` (equation steps), manim's `Angle`, `RightAngle`, `Brace`.
**Linear algebra:** `vec_plane` + `basis_vectors` + `apply_matrix` (the plane transforms; ghost grid stays),
`matrix_tex`, `tip_to_tail` (vector sum), `project` (projection).
**Probability / statistics / data:** `population` + `mark` (Bayes, rates), `drop_samples` on
`histogram_axes` (histograms building up, CLT), `bars`/`set_bars`, `pie_chart`, `line_chart`, `coins`,
`normal_curve` + `area_between` (tails, p-values), `prob_tree`.
**Computer science / programming:** `cells` + `Pointer` + `grey_out` (binary search, two pointers),
`swap` (sorting), `CodeTrace` (stepping through code), `bits` + `flip_bit`, `Queue`, `Stack`, `Tape`,
`linked_list`, `grid` + `fill_table` (dynamic programming), `node_graph` + `traverse` (BFS/DFS, trees),
`Machine` + `run_word` (automata), `neural_net` + `forward_pass` (machine learning).
**Physics / engineering:** `pendulum`, `spring_mass` (drive with `oscillate(tracker, A, T, damping)`),
`projectile` (+ TracedPath), `wave` (travelling), `field` and `flow` (vector fields, stream lines),
`coulomb` + `charge_dots` (electric fields), `forces` (free-body diagrams), `orbit`, `lens_diagram` (optics).
**Chemistry:** `chem` (structural formulas, chemfig syntax), `reaction` (equations, mhchem syntax),
`molecule` (ball and stick), `bohr` + `spin_shells` (atoms), `element_tile`.
**Biology / earth science:** `cycle` (water cycle, cell cycle, Krebs), `dna` + `unzip`, `flowchart` + `walk`
(pathways), `population` (genetics ratios), `bars` (populations over time).
**History / social sciences / humanities:** `timeline` + `drop_events`, `quote_card`, `flowchart` (causes ->
effects), `split_screen` (two sides of an argument), `RecapPanel`, `node_graph` (family trees, alliances).
**Economics / business:** `market` (supply and demand, curves shift, equilibrium follows), `line_chart`,
`bars`, `pie_chart`, `area_between` (surplus).

## Manim's own toolbox (use directly; all imported)
- Creation: Write, Create, DrawBorderThenFill, ShowIncreasingSubsets, SpiralIn, AddTextWordByWord,
  TypeWithCursor, Unwrite, Uncreate.
- Growing: GrowFromCenter, GrowFromEdge, GrowFromPoint, GrowArrow, SpinInFromNothing.
- Emphasis: Indicate, Circumscribe, Flash, FocusOn, Wiggle, ApplyWave, ShowPassingFlash, Blink, Broadcast.
- Movement: MoveAlongPath, Rotate, Rotating, Homotopy, PhaseFlow, TracedPath, AnimatedBoundary.
- Transform: Transform, ReplacementTransform, TransformFromCopy, TransformMatchingTex/Shapes, FadeTransform,
  CyclicReplace, Swap, ApplyMatrix, ApplyComplexFunction, ApplyPointwiseFunction, ClockwiseTransform.
- Composition: LaggedStart, AnimationGroup, Succession, ChangeSpeed.
- Numbers: ChangeDecimalToValue, ChangingDecimal, DecimalNumber, Integer, Variable.
- Mobjects: Axes, NumberPlane, ComplexPlane, PolarPlane, NumberLine, BarChart, SampleSpace,
  ParametricFunction, ImplicitFunction, Graph/DiGraph, Table/MathTable, Matrix, Code, Brace/BraceLabel,
  Arrow/CurvedArrow/DoubleArrow, Angle, ArcBrace, boolean shapes (Union, Intersection, Difference),
  ArrowVectorField, StreamLines, Surface, Sphere, Cube, Cone, Torus, polyhedra, ImageMobject (for an image
  file the user provides), SVGMobject (for an SVG file).
- 3D: ThreeDAxes, Surface, `self.set_camera_orientation`, `self.move_camera`, ambient rotation; text that
  should stay flat: `self.add_fixed_in_frame_mobjects`.
