# explainer_lib.py: what scenes can use

The core helpers are below; the full animation library for every subject is in references/catalog.md.

Everything comes in with `from explainer_lib import *` (which also imports all of manim).

## Base class and timing
```python
from explainer_lib import *
from beats_01_union import BEATS as B

class UnionConstruction(Explainer):
    def construct(self):
        title_card(self, r"Is $A \cup B$ regular?")          # also a chapter in the final MP4
        q = ctex(r"A \cup B \text{ regular?}", {"A": A_COL, "B": B_COL}, font_size=56)
        with self.say(B["question"]) as tr:                  # one narration block; waits for the audio to end
            self.play(Write(q), run_time=1.5)
            self.wait_until_bookmark("u")                    # the beat says: "... the <bookmark mark='u'/>union ..."
            self.play(Indicate(q), run_time=1)
            self.wait_to(tr, 0.9)                            # or: until 90% of the block has played
```
- `self.say(text)`: one narration block. Subtitles are made from it automatically, timed to the words.
- Bookmarks: put `<bookmark mark='name'/>` right before a word in the beat; `self.wait_until_bookmark("name")`
  waits until that word is spoken; `tr.time_until_bookmark("name")` gives the seconds left, e.g. as a
  run_time so an animation ENDS on the word. prenarrate prints every bookmark's time (`@name 3.4s`).
- `self.wait_to(tr, fraction)`: wait until that fraction of the block has played.
- `tr.duration` includes the block's closing pause; consecutive blocks are already spaced like sentences.
- Camera (every Explainer can move it): `zoom_to(self, mob, margin=1.6)`, `zoom_reset(self)`.

## The look: Selective V2, dark (kit/style.py)
The same design system as the study pages, always in its dark theme. kit/style.py sets it up on import.
- Colors are tokens: PAPER (background), INK (text), INK_MUTED (secondary text, notes, what is done),
  LINE_STRONG (every border, box, cell, edge), LINE (grid lines, hairlines), ACCENT (emerald: the key idea, the
  current thing, good), ACCENT_TINT (wash behind the current thing), DANGER (bad), WARNING (caveat), and the
  category palette DATA_1 ... DATA_12 (`series(i)`). Never write a hex value. manim's names (WHITE, BLUE,
  YELLOW, GREY_B...) are rebound to the nearest token, so they stay on palette, but prefer the tokens.
- Type: words in Instrument Sans (Tex prose too, via XeLaTeX), numbers read as data in Geist Mono, formulas
  in LaTeX math. Sizes by role: `TYPE["display" | "title" | "heading" | "body" | "small" | "label" | "data"]`.
- Shape: everything with an edge is square (no rounded boxes); dots are the only round decoration; no fills
  behind text, no gradients, no shadows. Things round by nature (states, nodes, particles) stay round.
- Emerald is rare: the key idea and what is happening now. Bright fills only on the thing being explained.

Parts (kit/text.py):
- `Frame(content, title=None, data=None, width=None, height=None)`: the one container. Square line_strong
  border drawn around `content` where it stands; the title sits in the top border on the left, facts (a
  string set as data, a `dot_word`, a `Meter`) on the right. `.box`, `.chrome`, `.body`;
  `self.play(Create(f.box), FadeIn(f.chrome), FadeIn(f.body))`; `self.play(f.set_data(dot_word("Accepted", OK_COL)))`.
- `dot_word(word, color, ring=False)`: a state as a dot and a word ("Accepted", "Rejected", "Idle" ring).
- `Meter(total, filled)`: progress as a row of dots; `self.play(m.fill_to(n))`.
- `words(text, kind="body")`: plain words (no TeX) in the type scale; kind="data" for numbers and codes.
- `with_stop(title)`: a title ending in the emerald stop (title_card already does this).
- `group_heading(text, width)`: label plus a thin rule, to split parts of a frame or panel.

## Colors (one per object family, the same in every video of a series)
A_COL, B_COL (the two main objects: DATA_1 slate, DATA_2 plum), KEY_COL (ε / the key idea: ACCENT), OK_COL
(success: ACCENT), BAD_COL (failure: DANGER), NOTE_COL (caveats: WARNING).

## Text and formulas
- `title_card(scene, text, sub=None)`: chapter title in display type with the emerald stop; marks a chapter for finish.py.
- `para(*lines, font_size=34)`: left-aligned multi-line prose (one Tex per line).
- `rows([(left_tex, right_tex or None), ...], font_size=40)`: two-column formulas with a shared right
  column; returns a VGroup with one VGroup per row; position it as a whole.
- `ctex(tex, colors, font_size=44)`: MathTex with colors on pieces, `ctex(r"A \cup B", {"A": A_COL})`.
  Every occurrence of a key is colored (also inside \mathcal{A}).
- `eq = morph(self, eq, new_tex, colors)`: one derivation step with TransformMatchingTex (the matching
  pieces glide into place); returns the new formula. Keep the same colors dict for every step.

## Strings, tapes, stacks
- `cells("aaabbb")` or `cells([r"q_0", "a"])`: a row of boxes, one symbol each. Each cell is VGroup(square, symbol).
- `segments(row, [(0, 1, "x", A_COL), (1, 3, "y", KEY_COL), (3, 6, "z", B_COL)])`: braces with labels
  under parts of a row (end exclusive) and colors those cells: the pumping-lemma split.
- `tape = Tape("0110", blanks=2)`: Turing-machine tape with a head; `self.play(tape.head_to(i))`,
  `self.play(tape.write(i, "1", color=KEY_COL))` (i counts from the first symbol, not the blanks).
- `st = Stack([r"\$"])`: PDA stack, top at the top; `self.play(st.push("a"))`, `self.play(st.pop())`.

## Tables, sets, number lines
- `grid(rows, col_labels=[...], row_labels=[...])`: a MathTable (transition table, truth table, DP table);
  `t.get_cell((r, c))` / `t.get_entries((r, c))` are 1-based and include the label row/column.
- `v = venn(("A", "B"))`, `venn_region(v, "A&B" | "A|B" | "A-B" | "B-A", color, opacity)`: two sets and a
  shaded region (FadeIn the region).
- `numline(lo, hi, step=1, length=10)`: NumberLine with numbers; `.n2p(x)` is the point for x.

## Automata (any DFA/NFA/PDA-style topic)
- `state(label, accepting=False, color=WHITE)`; `start_arrow(s)`; `token(color)` (a Dot to run along paths).
- `edge(s1, s2, angle=0.0, color=GREY_B)` and `loop(s, color=GREY_B)` return `(path, arrow)`: draw the
  arrow, and use the path for `MoveAlongPath` (angle > 0 bends to the left of travel). Two opposite
  transitions: two edges with angle=0.5, labels UP and DOWN.
- `elabel(path, text, direction=UP, buff=0.12, color=WHITE)`.
- Place machines in SurroundingRectangles with their name (D_A) and a one-line description to the right.

## Living automata (prefer these over hand-placed states and edges)
```python
mA = Machine({"q0": (-4.2, 1.2), "q1": (-1.4, 1.2)},                       # state -> position
             {("q0", "1"): "q1", ("q1", "1"): "q0", ("q0", "0"): "q0", ("q1", "0"): "q1"},
             start="q0", accept={"q1"}, color=A_COL, labels={"q0": "q_0", "q1": "q_1"})
mA.build(self, run_time=1.8)              # states pop in, arrows draw, labels fade in
ok = mA.run(self, "0110", tape=row)       # token travels the edges, states glow, tape steps, accept/reject flash
oks = run_word(self, [mA, mB], "0110", tape=row, pair=(pair_mob, lambda qs: rf"(q_{qs[0][1]}, p_{qs[1][1]})"),
               marks=["s0", "s1", "s2", "s3"])  # lockstep run; each step on its bookmarked word; live pair label
self.play(*reset([mA, mB]))               # clear glows and accept/reject colors
```
- Shared edges get one arrow with "0,1"; opposite edges bend apart; self-edges become loops. NFA targets can be
  sets (drawn; run() follows the first).
- run_word options: `step` (s per symbol), `verdict=False` (do the accept/reject moment yourself),
  `keep_tokens=True` (tokens stay in `self.tokens`), the live pair label stays in `self.pair_label`.
  An on-screen `pair` mobject is reused (it starts counting from there).
- `m.glow(q)` / `m.glow(q, False)`: fill or empty one state; `m.states[q]`, `m.paths[(src, dst)] = (path, arrow)`.

## Living helpers for any subject
```python
v = ValueTracker(0.3)
self.add(trace_point(axes, f, v, tangent=True), live_number(v, "x =").to_corner(UR))
self.play(v.animate.set_value(2.8), run_time=2)          # the dot rides the graph, the number counts along
swap(self, row, 0, 2)                                    # two cells of a cells() row trade places along arcs
g = node_graph([1, 2, 3, 4], [(1, 2), (1, 3), (3, 4)], layout="tree", root_vertex=1)
tok = traverse(self, g, [1, 2, 3, 4], label_visits=True, marks=[...])  # visit order, lit nodes and edges
ch = flowchart(["light hits the leaf", "water is split", "sugar is built"])   # any process
walk(self, ch, marks=[...])                              # a pulse runs along each arrow, the box lights up
```
- `node_graph(..., directed=True)` for a DiGraph; layout "kamada_kawai", "circular", "tree" or {v: (x, y)}.
  `traverse` leaves the visit numbers in `self.visit_numbers` and returns the token (FadeOut both).
- `flowchart(steps, direction=DOWN)` for a vertical process; `walk(..., upto=2)` to stop part-way.
- In run_word a yellow ring marks each machine's current state and travels with its token, and the label
  of the edge taken lights up.

## Attention
- `focus(self, *keep)` dims everything else; `unfocus(self)` restores (call it before changing dimmed objects).

## Anything else
Build small helpers in the scene file in the same style (trees, graphs with manim's `Graph`, code with
`Code`), keep the same beat structure and colors.

## Layout lessons
- Keep every mobject you add in a group you later FadeOut (labels left on screen were a real bug).
- Frame is about 14.2 x 8 units; keep content within x in [-6.5, 6.5], y in [-3.7, 3.7] (below y = -2.6 is where
  subtitles appear); put input/status text in a free corner, never on a box border.
- Multi-line prose: `para()` (a multi-line Tex centers its lines). Two-column formulas: `rows()` (`&&`
  alignment does not work across separate MathTex objects). Don't Write an empty VMobject.
- Keep animations short (1 to 2 seconds) and hold the still picture in between: a still renders twice as
  fast as animation, and it is easier to follow than a slow Write stretched over a whole sentence.
