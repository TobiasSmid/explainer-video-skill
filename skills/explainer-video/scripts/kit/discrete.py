"""Discrete math, number theory, combinatorics: modular clocks, Pascal's triangle, the sieve of
Eratosthenes, Euclid's algorithm as squares, dot arrays, logic gates and truth tables."""
from manim import *
from .style import *


def mod_clock(n, radius=2.0, center=ORIGIN, font_size=30):
    """n numbers 0..n-1 around a circle (modular arithmetic, cyclic groups, clock arithmetic).
    Hop around it with clock_steps()."""
    c = np.array(center, float)
    ring = Circle(radius=radius, color=GREY_D, stroke_width=2).move_to(c)
    pts = [c + radius * np.array([np.sin(TAU * k / n), np.cos(TAU * k / n), 0]) for k in range(n)]
    nums = VGroup(*[MathTex(str(k), font_size=font_size).move_to(c + (p - c) * 1.18) for k, p in enumerate(pts)])
    dots = VGroup(*[Dot(p, radius=0.06, color=GREY_B) for p in pts])
    g = VGroup(ring, dots, nums)
    g.points_on = pts
    g.n = n
    return g


def clock_steps(scene, clock, start, step, count, color=KEY_COL, run_time=0.5, marks=None):
    """A token hops `count` times by `step` around a mod_clock, from `start`; visited numbers light up.
    Returns the token."""
    n, pts = clock.n, clock.points_on
    tok = Dot(pts[start % n], radius=0.13, color=color).set_z_index(5)
    scene.play(FadeIn(tok, scale=0.5), clock[2][start % n].animate.set_color(color), run_time=0.3)
    cur = start
    c = clock[0].get_center()
    for k in range(count):
        if marks and k < len(marks) and marks[k]:
            scene.wait_until_bookmark(marks[k])
        nxt = (cur + step) % n
        ang = -TAU * (((nxt - cur) % n) or n) / n
        arc = Arc(radius=np.linalg.norm(pts[0] - c), start_angle=angle_of_vector(pts[cur] - c), angle=ang, arc_center=c)
        scene.play(MoveAlongPath(tok, arc), clock[2][nxt].animate.set_color(color), run_time=run_time)
        cur = nxt
    return tok


def pascal(rows, font_size=30, dx=0.75, dy=0.6, top=UP * 2.8):
    """Pascal's triangle as rows of numbers (binomial coefficients, counting paths). pascal(6)[r][k] is C(r, k)."""
    from math import comb
    g = VGroup()
    for r in range(rows):
        row = VGroup(*[MathTex(str(comb(r, k)), font_size=font_size).move_to(top + DOWN * r * dy + RIGHT * (k - r / 2) * dx)
                       for k in range(r + 1)])
        g.add(row)
    return g


def build_pascal(scene, tri, color=KEY_COL, run_time=0.5):
    """Row by row: each inner number flashes up from the two above it."""
    scene.play(FadeIn(tri[0]), run_time=run_time)
    for r in range(1, len(tri)):
        anims = []
        for k, m in enumerate(tri[r]):
            parents = [tri[r - 1][j] for j in (k - 1, k) if 0 <= j < len(tri[r - 1])]
            anims.append(AnimationGroup(*[TransformFromCopy(p, m) for p in parents[:1]],
                                        *([Indicate(parents[1], color=color, scale_factor=1.1)] if len(parents) > 1 else [])))
        scene.play(*anims, run_time=run_time)


def number_grid(n, cols=10, size=0.55, font_size=24):
    """Numbers 1..n in a grid of boxes (sieve, multiples, patterns). grid[k - 1] is the cell of k."""
    from explainer_lib import cells
    g = VGroup()
    for k in range(1, n + 1):
        c = VGroup(Square(size, color=GREY_D, stroke_width=1.5), MathTex(str(k), font_size=font_size))
        c[1].move_to(c[0])
        g.add(c)
    return g.arrange_in_grid(cols=cols, buff=0)


def sieve(scene, grid, n, color=KEY_COL, run_time=0.6, upto=None):
    """The sieve of Eratosthenes on a number_grid: each prime lights up, its multiples are crossed out."""
    alive = [True] * (n + 1)
    alive[0] = alive[1] = False
    scene.play(grid[0].animate.set_opacity(0.25), run_time=0.3)
    p = 2
    while p * p <= n and (upto is None or p <= upto):
        if alive[p]:
            mult = [m for m in range(p * p, n + 1, p) if alive[m]]
            for m in mult:
                alive[m] = False
            scene.play(grid[p - 1][0].animate.set_fill(color, opacity=0.35).set_stroke(color),
                       LaggedStart(*[grid[m - 1].animate.set_opacity(0.2) for m in mult], lag_ratio=0.05), run_time=run_time)
        p += 1
    rest = [k for k in range(2, n + 1) if alive[k]]
    scene.play(*[grid[k - 1][0].animate.set_fill(color, opacity=0.35).set_stroke(color) for k in rest], run_time=run_time)


def euclid_squares(scene, a, b, unit=None, run_time=0.6, color_cycle=None):
    """Euclid's algorithm as a picture: an a x b rectangle filled with the largest squares that fit, again and
    again; the last square size is gcd(a, b). Returns the squares."""
    unit = unit or min(6.0 / max(a, b), 4.0 / min(a, b))
    rect = Rectangle(width=a * unit, height=b * unit, color=WHITE)
    scene.play(Create(rect), run_time=0.5)
    x0, y0 = rect.get_corner(DL)[:2]
    x, y, w, h, k = x0, y0, a, b, 0
    squares = VGroup()
    while w > 0 and h > 0:
        s = min(w, h)
        n = max(w, h) // s
        batch = VGroup()
        for i in range(n):
            if w >= h:
                sq = Square(s * unit).move_to([x + (i * s + s / 2) * unit, y + s * unit / 2, 0])
            else:
                sq = Square(s * unit).move_to([x + s * unit / 2, y + (i * s + s / 2) * unit, 0])
            sq.set_fill(series(k), 0.45).set_stroke(WHITE, 2)
            batch.add(sq)
        scene.play(LaggedStart(*[GrowFromCenter(q) for q in batch], lag_ratio=0.2), run_time=run_time)
        squares.add(batch)
        if w >= h:
            x, w = x + n * s * unit, w - n * s
        else:
            y, h = y + n * s * unit, h - n * s
        k += 1
    return squares


def dot_array(rows, cols, color=A_COL, radius=0.09, buff=0.3):
    """A rows x cols array of dots (multiplication, counting, combinations, area)."""
    return VGroup(*[Dot(radius=radius, color=color) for _ in range(rows * cols)]).arrange_in_grid(rows=rows, cols=cols, buff=buff)


class Gate(VGroup):
    """A logic gate ("AND", "OR", "NOT", "XOR", "NAND", "NOR") with input and output wires.
    g = Gate("AND"); self.play(Create(g)); g.evaluate(self, [1, 0]) shows the values and lights the output."""

    def __init__(self, kind="AND", color=GREY_A, size=1.0):
        super().__init__()
        self.kind = kind.upper()
        k = self.kind.replace("N", "", 1) if self.kind in ("NAND", "NOR") else self.kind
        s = size
        if k == "AND":
            body = VMobject().set_points_as_corners([[-0.5 * s, 0.5 * s, 0], [0, 0.5 * s, 0]])
            body.append_vectorized_mobject(Arc(radius=0.5 * s, start_angle=PI / 2, angle=-PI, arc_center=[0, 0, 0]))
            body.add_line_to(np.array([-0.5 * s, -0.5 * s, 0]))
            body.add_line_to(np.array([-0.5 * s, 0.5 * s, 0]))
            out_x = 0.5 * s
        elif k in ("OR", "XOR"):
            back = ArcBetweenPoints([-0.5 * s, -0.5 * s, 0], [-0.5 * s, 0.5 * s, 0], angle=-PI / 3)
            top = ArcBetweenPoints([-0.5 * s, 0.5 * s, 0], [0.55 * s, 0, 0], angle=-PI / 5)
            bot = ArcBetweenPoints([0.55 * s, 0, 0], [-0.5 * s, -0.5 * s, 0], angle=-PI / 5)
            body = VGroup(back, top, bot)
            if k == "XOR":
                body.add(back.copy().shift(LEFT * 0.14 * s))
            out_x = 0.55 * s
        else:  # NOT
            body = Polygon([-0.45 * s, 0.45 * s, 0], [-0.45 * s, -0.45 * s, 0], [0.35 * s, 0, 0])
            out_x = 0.35 * s
        body.set_stroke(color, width=3)
        self.body = VGroup(body)
        if self.kind in ("NOT", "NAND", "NOR"):
            bubble = Circle(radius=0.08 * s, color=color, stroke_width=3).move_to([out_x + 0.08 * s, 0, 0])
            self.body.add(bubble)
            out_x += 0.16 * s
        n_in = 1 if self.kind == "NOT" else 2
        ys = [0] if n_in == 1 else [0.25 * s, -0.25 * s]
        self.ins = VGroup(*[Line([-1.0 * s, y, 0], [-0.45 * s, y, 0], color=color, stroke_width=3) for y in ys])
        self.out = Line([out_x, 0, 0], [out_x + 0.55 * s, 0, 0], color=color, stroke_width=3)
        self.label = Tex(self.kind, font_size=22, color=GREY_B).move_to([-0.05 * s, 0, 0])
        self.add(self.body, self.ins, self.out, self.label)

    def value(self, inputs):
        a = inputs[0]
        b = inputs[1] if len(inputs) > 1 else 0
        return {"AND": a & b, "OR": a | b, "XOR": a ^ b, "NAND": 1 - (a & b), "NOR": 1 - (a | b), "NOT": 1 - a}[self.kind]

    def evaluate(self, scene, inputs, run_time=0.6):
        col = lambda v: OK_COL if v else GREY_D
        labs = VGroup(*[MathTex(str(v), font_size=30, color=col(v)).next_to(w, LEFT, buff=0.1) for v, w in zip(inputs, self.ins)])
        out = self.value(inputs)
        olab = MathTex(str(out), font_size=34, color=col(out)).next_to(self.out, RIGHT, buff=0.1)
        scene.play(FadeIn(labs), *[w.animate.set_color(col(v)) for v, w in zip(inputs, self.ins)], run_time=run_time * 0.5)
        scene.play(self.out.animate.set_color(col(out)), FadeIn(olab, scale=1.4), run_time=run_time * 0.5)
        return VGroup(labs, olab)


def truth_table(names, f, font_size=34):
    """A truth table for the boolean function f over the variables `names` (e.g. ["A", "B"], lambda a, b: a and b).
    Returns a MathTable with an output column; fill or highlight rows with fill_table / Spotlight."""
    from itertools import product
    rows = [[str(int(v)) for v in vals] + [str(int(bool(f(*vals))))] for vals in product([0, 1], repeat=len(names))]
    t = MathTable(rows, col_labels=[MathTex(n) for n in names] + [MathTex("f")], include_outer_lines=True,
                  line_config={"stroke_width": 1.5, "color": GREY_B}, element_to_mobject_config={"font_size": font_size})
    return t.scale_to_fit_height(min(t.height, 6))
