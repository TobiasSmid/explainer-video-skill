# Catalog: what to show, and what to use for it

Everything below comes in with `from explainer_lib import *`. The library (scripts/kit/, one module per area)
is a fast, tested starting point, not a limit: Manim is just Python, so when nothing here fits the idea,
build the animation from scratch: references/custom.md has the toolkit and the sketch -> preview -> use loop
(`python3 preview.py sketch.py Sketch` renders a test scene to a contact sheet you can look at).
Full list with signatures: `python3 -c "import explainer_lib as e; e.kit_index()"`.

Read references/animation.md for the principles (show the process, highlight where we are, transform
instead of replace, variety). Signatures are in each function's docstring: `python3 -c "import explainer_lib
as e; help(e.riemann)"`.

## By what you want to show (any subject)
| You want to show... | Use |
|---|---|
| a definition / key term | `term_card(term, lines)` (a `Frame` with the term in its border) |
| any group of content, a panel, a machine with its name | `Frame(content, title=..., data=...)` |
| a state or verdict (accepted, failed, waiting) | `dot_word(word, color)`, in a frame border via `set_data` |
| progress, capacity, how many of n | `Meter(n, k)` |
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
| a note on one part of a formula | `brace_note(part, "what it means")` |
| a wrong idea, crossed out | `strike(self, mob)` |
| a verdict ("correct", "QED", "contradiction") | `stamp(self, text)` |
| walking through parts one at a time | `Spotlight(first)` + `.to(next)` |
| a tiny detail, enlarged | `magnify(self, point, at=...)` |
| before vs after on one picture | `ghost(mob)` (faded copy left behind) |
| "pause and think" before an answer | `ponder(self, seconds)` |
| where we are in a long video | `ChapterMap(names)` + `.at(i)` |
| "click here" / pointing like a tutorial | `cursor()` + `point_at(self, cur, target)` |
| values as colors (a matrix, weights, a grid) | `heatmap(matrix, rows, cols)` |
| quantities that trade off live (energy, money) | `live_bars(trackers, labels)` |
| a trend fitted to data | `regression(self, axes, points)` |
| layers / levels / a hierarchy of parts | `layers(names)` |
| weighing two sides | `Balance()` + `.put(self, mob, side)` + tilt |
| a 2x2 grid of categories | `quadrants([TL, TR, BL, BR], x_label, y_label)` |

## By subject (examples, not limits)
**Calculus / analysis:** `riemann` (rectangles get thinner), `area_between` (area follows trackers),
`secant_to_tangent` (derivative as a limit), `approximations` (Taylor/Fourier partial sums morphing),
`slope_field` (ODEs), `trace_point` (dot riding a graph, tangent), `fourier_coeffs` + `epicycles` (drawing
any shape with rotating circles).
**Algebra / arithmetic / geometry:** `number_hops` (steps on a number line), `area_model` ((a + b)^2,
multiplication), `pie`, `fraction_bar`, `unit_circle` (sin and cos live), `triangle` (labeled corners and
sides), `pythagoras` (the rearrangement proof), `trace_curve` (a dot drawing any parametric curve: cycloids,
Lissajous figures, spirals), `morph` (equation steps), manim's `Angle`, `RightAngle`, `Brace`.
**Complex numbers:** `complex_multiply` (the plane rotates and scales), `complex_map` (z^2, e^z deform the plane).
**Discrete math / number theory / combinatorics:** `mod_clock` + `clock_steps` (modular arithmetic),
`pascal` + `build_pascal`, `number_grid` + `sieve` (primes), `euclid_squares` (gcd as squares), `dot_array`.
**Logic / digital circuits:** `Gate("AND" | "OR" | "NOT" | "XOR" | "NAND" | "NOR")` + `.evaluate(self, [1, 0])`,
`truth_table(names, f)`.
**Linear algebra:** `vec_plane` + `basis_vectors` + `apply_matrix` (the plane transforms; ghost grid stays),
`matrix_tex`, `tip_to_tail` (vector sum), `project` (projection).
**Probability / statistics / data:** `population` + `mark` (Bayes, rates), `drop_samples` on
`histogram_axes` (histograms building up, CLT), `bars`/`set_bars`, `pie_chart`, `line_chart`, `coins`,
`normal_curve` + `area_between` (tails, p-values), `prob_tree`.
**Computer science / programming:** `cells` + `Pointer` + `grey_out` (binary search, two pointers),
`swap` (sorting), `CodeTrace` (stepping through code), `bits` + `flip_bit`, `Queue`, `Stack`, `Tape`,
`linked_list`, `grid` + `fill_table` (dynamic programming), `node_graph` + `traverse` (BFS/DFS, trees),
`Machine` + `run_word` (automata), `sort_bars` + `compare_swap` + `mark_done` (sorting algorithms),
`slide_window` (convolution, image filters, moving windows), `hash_buckets` + `into_bucket` (hash tables).
**Machine learning / optimisation:** `neural_net` + `forward_pass`, `gradient_descent` (a ball stepping
downhill), `regression` (fitting a line, residuals), `heatmap` (attention, confusion matrices).
**Physics / engineering:** `pendulum`, `spring_mass` (drive with `oscillate(tracker, A, T, damping)`),
`projectile` (+ TracedPath), `wave` (travelling), `field` and `flow` (vector fields, stream lines),
`coulomb` + `charge_dots` (electric fields), `forces` (free-body diagrams), `orbit`, `lens_diagram` (optics),
`refraction` (Snell's law, total internal reflection), `GasBox` (particles: gases, diffusion, temperature),
`circuit` + `flow_current` (batteries, resistors, bulbs, switches), `live_bars` (energy bars).
**Chemistry:** `chem` (structural formulas, chemfig syntax), `reaction` (equations, mhchem syntax),
`molecule` (ball and stick), `bohr` + `spin_shells` (atoms), `element_tile`, `energy_diagram` (activation
energy, Delta H, catalysts).
**Biology / earth science:** `cycle` (water cycle, cell cycle, Krebs), `dna` + `unzip`, `flowchart` + `walk`
(pathways), `population` (genetics ratios), `bars` (populations over time).
**History / social sciences / humanities:** `timeline` + `drop_events`, `quote_card`, `flowchart` (causes ->
effects), `split_screen` (two sides of an argument), `Balance` (weighing arguments), `RecapPanel`,
`node_graph` (family trees, alliances), `layers` (social strata, levels of government).
**Economics / business:** `market` (supply and demand, curves shift, equilibrium follows), `line_chart`,
`bars`, `pie_chart`, `area_between` (surplus), `quadrants` (SWOT, payoff matrices), `live_bars`.
**Networks / systems / engineering:** `layers` (OSI model, software stacks), `flowchart`, `node_graph`,
`circuit`, `Gate`.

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
