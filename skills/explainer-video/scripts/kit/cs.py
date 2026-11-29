"""Computer science and programming: pointers over arrays, ranges greyed out (binary search), code with a
moving line highlight, bits, queues, linked lists, dynamic-programming tables filling in, neural networks
with a forward pass."""
from manim import *
from .style import *


class Pointer(VGroup):
    """An arrow with a name above (or below) a cell of a cells() row: lo, hi, i, j...
    p = Pointer(row, 0, "i"); self.play(FadeIn(p)); self.play(p.to(3))"""

    def __init__(self, row, i, name, color=KEY_COL, side=UP):
        super().__init__()
        self.row, self.side, self.i = row, side, i
        self.arrow = Arrow(side * 0.9, ORIGIN, buff=0, color=color, stroke_width=4, max_tip_length_to_length_ratio=0.35)
        self.label = MathTex(name, color=color, font_size=32).next_to(self.arrow, side, buff=0.05)
        self.add(self.arrow, self.label)
        self._place(i)

    def _place(self, i):
        cell = self.row[i]
        self.next_to(cell, self.side, buff=0.05)
        return self

    def to(self, i):
        self.i = i
        return self.animate.next_to(self.row[i], self.side, buff=0.05)


def grey_out(row, lo, hi, opacity=0.25):
    """Animations that fade cells lo..hi-1 of a cells() row (ruled out: binary search, eliminated cases)."""
    return [row[k].animate.set_opacity(opacity) for k in range(lo, hi)]


class CodeTrace(VGroup):
    """Code with a highlight bar that steps through lines: tracing a program, an algorithm's pseudocode.
    ct = CodeTrace("def f(n):\\n    return n * 2"); self.play(FadeIn(ct)); ct.go(self, 2)  (lines count from 1)"""

    def __init__(self, code, language="python", font_size=24, color=KEY_COL):
        super().__init__()
        self.code = Code(code_string=code, language=language, add_line_numbers=True, formatter_style="monokai",
                         background="rectangle", paragraph_config={"font_size": font_size})
        self.lines = self.code.code_lines
        line0 = self.lines[0]
        self.bar = Rectangle(width=self.code.width - 0.1, height=line0.height + 0.12, fill_color=color,
                             fill_opacity=0.18, stroke_color=color, stroke_width=1.5).set_z_index(-1)
        self.bar.move_to([self.code.get_center()[0], line0.get_center()[1], 0]).set_opacity(0)
        self.add(self.code, self.bar)

    def go(self, scene, n, run_time=0.4):
        y = self.lines[n - 1].get_center()[1]
        target = [self.code.get_center()[0], y, 0]
        if self.bar.get_fill_opacity() == 0:
            self.bar.move_to(target)
            scene.play(self.bar.animate.set_fill(opacity=0.18).set_stroke(opacity=1), run_time=run_time)
        else:
            scene.play(self.bar.animate.move_to(target), run_time=run_time)


def bits(value, width=8, size=0.6):
    """The binary digits of value as a row of cells (most significant first)."""
    from explainer_lib import cells
    return cells(format(value, f"0{width}b"), size=size)


def flip_bit(scene, row, i, run_time=0.5):
    cell = row[i]
    new = "1" if cell[1].get_tex_string() == "0" else "0"
    t = MathTex(new, font_size=40, color=KEY_COL).move_to(cell[0])
    scene.play(Transform(cell[1], t), Indicate(cell[0], color=KEY_COL), run_time=run_time)


class Queue(VGroup):
    """A FIFO queue drawn left to right: enqueue at the right, dequeue from the left (BFS, scheduling).
    `at`: where the first item sits. self.play(q.enqueue(5)); self.play(q.dequeue())"""

    def __init__(self, items=(), size=0.7, color=GREY_B, at=ORIGIN):
        super().__init__()
        self.size, self.color, self.items, self.at = size, color, [], np.array(at, float)
        self.frame = VGroup()
        self.add(self.frame)
        for s in items:
            self._box(s)

    def _box(self, s):
        b = VGroup(Square(self.size, color=self.color, stroke_width=2), MathTex(str(s), font_size=36))
        b[1].move_to(b[0])
        if self.items:
            b.next_to(self.items[-1], RIGHT, buff=0)
        else:
            b.move_to(self.at)
        self.items.append(b)
        self.add(b)
        return b

    def enqueue(self, s):
        return FadeIn(self._box(s), shift=LEFT * 0.4)

    def dequeue(self):
        b = self.items.pop(0)
        self.remove(b)
        self.at = self.items[0].get_center() if self.items else self.at
        return AnimationGroup(FadeOut(b, shift=LEFT * 0.6),
                              *[m.animate.shift(LEFT * self.size) for m in self.items])


def linked_list(values, size=0.7, gap=0.6, color=GREY_B):
    """Nodes (value | next) joined by arrows, ending in a null mark. Returns VGroup(nodes, arrows)."""
    nodes, arrows = VGroup(), VGroup()
    for v in values:
        val = VGroup(Square(size, color=color, stroke_width=2), MathTex(str(v), font_size=34))
        val[1].move_to(val[0])
        nxt = Rectangle(width=size * 0.5, height=size, color=color, stroke_width=2).next_to(val[0], RIGHT, buff=0)
        nodes.add(VGroup(val, nxt, Dot(nxt.get_center(), radius=0.05)))
    nodes.arrange(RIGHT, buff=gap)
    for a, b in zip(nodes, nodes[1:]):
        arrows.add(Arrow(a[2].get_center(), b[0][0].get_left(), buff=0, stroke_width=3, color=GREY_A,
                         max_tip_length_to_length_ratio=0.3))
    null = MathTex(r"\varnothing", font_size=30, color=GREY_B).next_to(nodes[-1], RIGHT, buff=gap * 0.6)
    arrows.add(Arrow(nodes[-1][2].get_center(), null.get_left(), buff=0.05, stroke_width=3, color=GREY_A,
                     max_tip_length_to_length_ratio=0.3), null)
    return VGroup(nodes, arrows)


def fill_table(scene, table, entries, deps=None, color=KEY_COL, run_time=0.5, marks=None):
    """Fill cells of a grid()/MathTable one by one (dynamic programming, truth tables, multiplication tables).
    entries: [((row, col), "tex")], 1-based like table.get_cell. deps[k]: cells this entry is computed
    from, highlighted with arrows while it is filled."""
    for k, ((r, c), tex) in enumerate(entries):
        if marks and k < len(marks) and marks[k]:
            scene.wait_until_bookmark(marks[k])
        cell = table.get_cell((r, c))
        val = MathTex(tex, font_size=34, color=color).move_to(cell)
        flashes = []
        for (r2, c2) in (deps[k] if deps else []):
            src = table.get_cell((r2, c2))
            flashes += [Indicate(src, color=color),
                        ShowPassingFlash(Arrow(src.get_center(), cell.get_center(), buff=0.25, color=color), time_width=0.8)]
        scene.play(*flashes, FadeIn(val, scale=1.4), cell.animate.set_fill(color, opacity=0.15), run_time=run_time)
        scene.play(val.animate.set_color(WHITE), run_time=0.15)


def neural_net(layers, width=8, height=4.5, radius=0.18, color=GREY_B):
    """Layers of neurons fully connected (a neural network). layers: neurons per layer, e.g. [3, 5, 4, 2].
    Returns VGroup(neuron_layers, edge_layers); run it with forward_pass()."""
    cols = VGroup()
    for i, n in enumerate(layers):
        col = VGroup(*[Circle(radius=radius, color=color, stroke_width=2, fill_color=BLACK, fill_opacity=1) for _ in range(n)])
        col.arrange(DOWN, buff=min(0.35, (height - n * 2 * radius) / max(n - 1, 1)))
        col.move_to([-width / 2 + i * width / max(len(layers) - 1, 1), 0, 0])
        cols.add(col)
    edges = VGroup()
    for a, b in zip(cols, cols[1:]):
        edges.add(VGroup(*[Line(x.get_right(), y.get_left(), stroke_width=1, color=GREY_D) for x in a for y in b]))
    return VGroup(cols, edges.set_z_index(-1))


def forward_pass(scene, net, activations=None, color=KEY_COL, run_time=0.6):
    """Signal flows layer by layer: edges flash, neurons light up by activation (0-1, random if None)."""
    cols, edges = net
    rng = np.random.default_rng(1)
    for i, col in enumerate(cols):
        acts = activations[i] if activations else rng.random(len(col))
        anims = [n.animate.set_fill(color, opacity=float(a)) for n, a in zip(col, acts)]
        if i:
            anims.append(LaggedStart(*[ShowPassingFlash(e.copy().set_stroke(color, width=2), time_width=0.5)
                                       for e in edges[i - 1]], lag_ratio=0.002))
        scene.play(*anims, run_time=run_time)


def sort_bars(values, width=0.55, unit=0.35, color=A_COL, show_values=True, font_size=24):
    """An array drawn as bars (sorting algorithms). Compare and swap with compare_swap(); bars[i] is the bar
    at position i (the list is kept in step with the picture)."""
    g = VGroup()
    for v in values:
        r = Rectangle(width=width, height=max(0.05, v * unit), fill_color=color, fill_opacity=0.8, stroke_width=1)
        b = VGroup(r)
        if show_values:
            b.add(MathTex(str(v), font_size=font_size).next_to(r, DOWN, buff=0.1))
        b.value = v
        g.add(b)
    g.arrange(RIGHT, buff=0.15, aligned_edge=DOWN)
    return g


def compare_swap(scene, bars, i, j, swap_if=lambda a, b: a > b, color=KEY_COL, run_time=0.6):
    """Light up bars i and j; if swap_if(value_i, value_j), they trade places. Returns True if swapped."""
    a, b = bars[i], bars[j]
    scene.play(a[0].animate.set_fill(color), b[0].animate.set_fill(color), run_time=run_time * 0.35)
    swapped = swap_if(a.value, b.value)
    if swapped:
        pa, pb = a.get_x(), b.get_x()
        scene.play(a.animate(path_arc=-PI / 2).set_x(pb), b.animate(path_arc=-PI / 2).set_x(pa), run_time=run_time)
        bars.submobjects[i], bars.submobjects[j] = b, a
    scene.play(bars[i][0].animate.set_fill(A_COL), bars[j][0].animate.set_fill(A_COL), run_time=run_time * 0.25)
    return swapped


def mark_done(scene, bars, idxs, color=OK_COL, run_time=0.3):
    scene.play(*[bars[i][0].animate.set_fill(color) for i in idxs], run_time=run_time)


def slide_window(scene, grid_cells, size, positions, color=KEY_COL, run_time=0.5, marks=None, on_step=None):
    """A window of `size` (rows, cols) sliding over a 2D arrangement of cells (convolution, image filters,
    moving averages, pattern search). grid_cells[r][c] are the cells; positions: [(r, c), ...] top-left corners.
    on_step(k, covered_cells) can return extra animations per step. Returns the window."""
    def covered(r, c):
        return VGroup(*[grid_cells[r + i][c + j] for i in range(size[0]) for j in range(size[1])])
    win = SurroundingRectangle(covered(*positions[0]), color=color, buff=0.03, stroke_width=5)
    scene.play(Create(win), run_time=0.4)
    for k, (r, c) in enumerate(positions):
        if marks and k < len(marks) and marks[k]:
            scene.wait_until_bookmark(marks[k])
        cv = covered(r, c)
        extra = on_step(k, cv) if on_step else []
        scene.play(win.animate.move_to(cv), *extra, run_time=run_time)
    return win


def hash_buckets(n, width=1.0, height=0.6, font_size=26):
    """n numbered buckets in a column (hash tables, bins); add items with into_bucket()."""
    g = VGroup()
    for k in range(n):
        g.add(VGroup(Rectangle(width=width, height=height, color=GREY_B, stroke_width=2),
                     MathTex(str(k), font_size=font_size, color=GREY_B)))
        g[-1][1].next_to(g[-1][0], LEFT, buff=0.15)
    g.arrange(DOWN, buff=0.08)
    g.items = {k: VGroup() for k in range(n)}
    return g


def into_bucket(scene, buckets, item, k, run_time=0.6, color=KEY_COL):
    """Move an item (any mobject) into bucket k, chaining after what is already there."""
    row = buckets.items[k]
    h = min(item.height, buckets[k][0].height * 0.7)
    w = item.width * h / item.height
    target = (row[-1].get_right() + RIGHT * (0.2 + w / 2)) if len(row) else buckets[k][0].get_center()
    scene.play(item.animate.scale_to_fit_height(h).move_to(target), Indicate(buckets[k][0], color=color), run_time=run_time)
    row.add(item)
