"""Math of every level: calculus (Riemann sums, areas, secant -> tangent, approximations, slope fields,
Fourier epicycles), number lines, area models, fractions, the unit circle, triangles, linear algebra
(planes, basis vectors, matrices as transformations, vector sums, projections)."""
from manim import *
from .style import *


# ---- Calculus ----
def riemann(scene, axes, graph, x_range, dxs=(1, 0.5, 0.25, 0.1), color=A_COL, run_time=1.0, marks=None):
    """Rectangles under a graph that get thinner and thinner (the integral as a limit). Returns the rectangles."""
    kw = dict(x_range=x_range, fill_opacity=0.55, color=[color, KEY_COL])
    rects = axes.get_riemann_rectangles(graph, dx=dxs[0], stroke_width=1, **kw)
    scene.play(LaggedStart(*[GrowFromEdge(r, DOWN) for r in rects], lag_ratio=0.08), run_time=run_time)
    for k, dx in enumerate(dxs[1:]):
        if marks and k < len(marks) and marks[k]:
            scene.wait_until_bookmark(marks[k])
        new = axes.get_riemann_rectangles(graph, dx=dx, stroke_width=max(0.3, min(1, dx * 2)), **kw)
        scene.play(Transform(rects, new), run_time=run_time)
    return rects


def area_between(axes, graph, a, b, color=A_COL, opacity=0.45):
    """Shaded area under `graph` from a to b; a and b may be numbers or ValueTrackers (then it follows them)."""
    val = lambda v: v.get_value() if isinstance(v, ValueTracker) else v
    return always_redraw(lambda: axes.get_area(graph, x_range=(val(a), max(val(a) + 1e-3, val(b))),
                                               color=color, opacity=opacity))


def secant_to_tangent(axes, f, x0, h, color=KEY_COL, length=5):
    """Secant line through x0 and x0 + h (a ValueTracker); animate h toward 0 and it becomes the tangent:
    the derivative. Returns a self-redrawing VGroup (line, two dots, the h brace)."""
    def build():
        x1 = x0 + h.get_value()
        p0, p1 = axes.c2p(x0, f(x0)), axes.c2p(x1, f(x1))
        d = normalize(p1 - p0) if np.linalg.norm(p1 - p0) > 1e-6 else RIGHT
        g = VGroup(Line(p0 - d * length / 2, p0 + d * length / 2, color=color, stroke_width=3),
                   Dot(p0, color=WHITE, radius=0.07), Dot(p1, color=color, radius=0.07))
        if abs(p1[0] - p0[0]) > 0.25:
            g.add(BraceBetweenPoints(axes.c2p(x0, 0), axes.c2p(x1, 0), DOWN, color=GREY_B))
        return g
    return always_redraw(build)


def approximations(scene, axes, funcs, x_range, labels=None, color=KEY_COL, run_time=1.2, marks=None, label_at=UR):
    """Successive approximations morphing into each other (Taylor polynomials, Fourier partial sums, Newton
    steps...). funcs: list of python functions. Returns (graph, label)."""
    g = axes.plot(funcs[0], x_range=x_range, color=color)
    lab = None
    if labels:
        lab = MathTex(labels[0], color=color, font_size=36).to_corner(label_at)
    scene.play(Create(g), *([FadeIn(lab)] if lab else []), run_time=run_time)
    for k, f in enumerate(funcs[1:], 1):
        if marks and k - 1 < len(marks) and marks[k - 1]:
            scene.wait_until_bookmark(marks[k - 1])
        new = axes.plot(f, x_range=x_range, color=color)
        anims = [Transform(g, new)]
        if lab is not None:
            anims.append(Transform(lab, MathTex(labels[k], color=color, font_size=36).move_to(lab)))
        scene.play(*anims, run_time=run_time)
    return g, lab


def slope_field(axes, f, x_step=0.5, y_step=0.5, seg=0.3, color=GREY_B):
    """Short segments with slope f(x, y) on a grid: a differential equation's direction field."""
    g = VGroup()
    (x0, x1), (y0, y1) = axes.x_range[:2], axes.y_range[:2]
    for x in np.arange(x0, x1 + 1e-9, x_step):
        for y in np.arange(y0, y1 + 1e-9, y_step):
            s = f(x, y)
            d = normalize(axes.c2p(x + 1, y + s) - axes.c2p(x, y))
            c = axes.c2p(x, y)
            g.add(Line(c - d * seg / 2, c + d * seg / 2, color=color, stroke_width=2))
    return g


def fourier_coeffs(mob, n=21, samples=600):
    """Fourier coefficients [(freq, complex)] of a closed shape (any mobject outline, e.g. a Circle, a
    Tex letter's outline), largest first: feed them to epicycles()."""
    path = mob.family_members_with_points()[0] if not len(mob.points) else mob
    pts = np.array([path.point_from_proportion(t) for t in np.linspace(0, 1, samples, endpoint=False)])
    z = pts[:, 0] + 1j * pts[:, 1]
    c = np.fft.fft(z) / samples
    freqs = np.fft.fftfreq(samples, 1 / samples).astype(int)
    keep = sorted(range(samples), key=lambda i: -abs(c[i]))[:n]
    return [(int(freqs[i]), complex(c[i])) for i in keep]


def epicycles(coeffs, t, center=ORIGIN, scale=1.0, color=A_COL, circle_color=GREY_C):
    """Rotating arrows tip to tail (3b1b's Fourier drawing). t: a ValueTracker going 0 -> 1 for one turn.
    Draws around `center`, sized by `scale`. Returns (arms, tip): add both, then
    TracedPath(tip.get_center, stroke_color=KEY_COL) and animate t."""
    def chain_points():
        p, out = np.array(center, float), []
        for n, c in coeffs:
            z = scale * c * np.exp(2j * np.pi * n * t.get_value())
            q = p + np.array([z.real, z.imag, 0])
            out.append((p, q, abs(c)))
            p = q
        return out
    def build():
        g = VGroup()
        for p, q, r in chain_points():
            if r > 0.02:
                g.add(Circle(radius=r, stroke_width=1, color=circle_color, stroke_opacity=0.6).move_to(p))
            g.add(Line(p, q, color=color, stroke_width=2))
        return g
    arms = always_redraw(build)
    tip = always_redraw(lambda: Dot(chain_points()[-1][1], radius=0.04, color=KEY_COL))
    return arms, tip


# ---- Numbers, arithmetic, algebra, geometry ----
def number_hops(scene, line, values, color=KEY_COL, run_time=0.7, labels=True, marks=None):
    """A dot hopping along a number line through `values` on arcs, with the step size on each arc
    (sequences, addition, iterations). Returns VGroup(dot, arcs)."""
    dot = Dot(line.n2p(values[0]), color=color).set_z_index(3)
    arcs = VGroup()
    scene.play(FadeIn(dot, scale=0.5), run_time=0.3)
    for k, (a, b) in enumerate(zip(values, values[1:])):
        if marks and k < len(marks) and marks[k]:
            scene.wait_until_bookmark(marks[k])
        arc = ArcBetweenPoints(line.n2p(a), line.n2p(b), angle=-PI / 2.2 if b > a else PI / 2.2, color=color)
        arcs.add(arc)
        anims = [Create(arc), MoveAlongPath(dot, arc.copy())]
        if labels:
            d = b - a
            lab = MathTex(("+" if d >= 0 else "") + (f"{d:g}"), font_size=26, color=color)
            lab.next_to(arc, UP if b > a else DOWN, buff=0.05)
            arcs.add(lab)
            anims.append(FadeIn(lab))
        scene.play(*anims, run_time=run_time)
    return VGroup(dot, arcs)


def area_model(widths, heights, labels=None, colors=None, unit=0.9, font_size=32):
    """A rectangle split into a grid of parts (area models: (a + b)^2, multiplication, distributivity,
    probabilities as areas). widths/heights: part sizes; labels[i][j]: TeX for the part. Returns a VGroup of rows."""
    rows = VGroup()
    y = 0
    for i, h in enumerate(heights):
        row, x = VGroup(), 0
        for j, w in enumerate(widths):
            col = (colors[i][j] if colors else series(i * len(widths) + j))
            r = Rectangle(width=w * unit, height=h * unit, stroke_color=WHITE, stroke_width=2,
                          fill_color=col, fill_opacity=0.35).move_to([x + w * unit / 2, -y - h * unit / 2, 0])
            cell = VGroup(r)
            if labels:
                cell.add(MathTex(labels[i][j], font_size=font_size).move_to(r))
            row.add(cell)
            x += w * unit
        rows.add(row)
        y += h * unit
    return rows.move_to(ORIGIN)


def pie(n, k=0, radius=1.3, color=A_COL):
    """A disc cut into n equal slices, the first k filled (fractions, probabilities). Returns the slices."""
    return VGroup(*[AnnularSector(inner_radius=0, outer_radius=radius, angle=TAU / n, start_angle=PI / 2 - (i + 1) * TAU / n,
                                  fill_color=color, fill_opacity=0.75 if i < k else 0.0, stroke_color=WHITE, stroke_width=2)
                    for i in range(n)])


def fraction_bar(n, k=0, width=6, height=0.6, color=A_COL):
    """A bar cut into n equal parts, the first k filled."""
    w = width / n
    return VGroup(*[Rectangle(width=w, height=height, stroke_color=WHITE, stroke_width=2, fill_color=color,
                              fill_opacity=0.75 if i < k else 0) for i in range(n)]).arrange(RIGHT, buff=0)


def unit_circle(theta, radius=2.0, center=ORIGIN, show_values=True):
    """The unit circle with the angle theta (a ValueTracker, radians): the radius, the angle arc, cos in
    blue along x, sin in red along y, and live values. Returns (circle_and_axes, live_parts)."""
    c = np.array(center, float)
    base = VGroup(Line(c + LEFT * radius * 1.25, c + RIGHT * radius * 1.25, color=GREY_B, stroke_width=2),
                  Line(c + DOWN * radius * 1.25, c + UP * radius * 1.25, color=GREY_B, stroke_width=2),
                  Circle(radius=radius, color=WHITE, stroke_width=2).move_to(c))
    def build():
        a = theta.get_value()
        p = c + radius * np.array([np.cos(a), np.sin(a), 0])
        foot = np.array([p[0], c[1], 0])
        g = VGroup(Line(c, p, color=WHITE, stroke_width=3), Dot(p, color=KEY_COL),
                   Line(c, foot, color=BLUE_C, stroke_width=6), Line(foot, p, color=RED_C, stroke_width=6))
        if a % TAU > 0.05:
            g.add(Arc(radius=0.45, start_angle=0, angle=a % TAU, arc_center=c, color=KEY_COL))
        if show_values:
            g.add(MathTex(rf"\cos\theta = {np.cos(a):.2f}", color=BLUE_C, font_size=30).move_to(c + [radius * 2.1, 0.4, 0]),
                  MathTex(rf"\sin\theta = {np.sin(a):.2f}", color=RED_C, font_size=30).move_to(c + [radius * 2.1, -0.2, 0]))
        return g
    return base, always_redraw(build)


def triangle(points, vertex_labels=None, side_labels=None, color=WHITE, font_size=32):
    """A triangle with labeled corners (outside) and sides (at their midpoints, outside). Returns
    VGroup(polygon, vertex labels, side labels)."""
    P = [np.array([*p, 0]) if len(p) == 2 else np.array(p) for p in points]
    poly = Polygon(*P, color=color, stroke_width=3)
    cen = sum(P) / 3
    vl, sl = VGroup(), VGroup()
    for i, p in enumerate(P):
        if vertex_labels:
            vl.add(MathTex(vertex_labels[i], font_size=font_size).move_to(p + normalize(p - cen) * 0.35))
        if side_labels:
            q = P[(i + 1) % 3]
            m = (p + q) / 2
            sl.add(MathTex(side_labels[i], font_size=font_size, color=KEY_COL).move_to(m + normalize(m - cen) * 0.35))
    return VGroup(poly, vl, sl)


# ---- Linear algebra ----
def _grid(plane):
    """The moving NumberPlane of a vec_plane() (or the plane itself)."""
    return plane[-1] if isinstance(plane, VGroup) and not isinstance(plane, NumberPlane) and isinstance(plane[-1], NumberPlane) else plane


def vec_plane(x_range=(-7, 7, 1), y_range=(-4, 4, 1), faded=True):
    """A NumberPlane for vectors and transformations (with a faint copy of the original grid behind it)."""
    plane = NumberPlane(x_range=x_range, y_range=y_range,
                        background_line_style={"stroke_color": BLUE_D, "stroke_width": 1.5, "stroke_opacity": 0.8})
    if faded:
        ghost = NumberPlane(x_range=x_range, y_range=y_range, axis_config={"stroke_opacity": 0.3},
                            background_line_style={"stroke_color": GREY, "stroke_width": 1, "stroke_opacity": 0.25})
        return VGroup(ghost, plane)
    return plane


def basis_vectors(plane=None):
    """i-hat (green) and j-hat (red), the columns of every matrix."""
    o = _grid(plane).c2p(0, 0) if plane is not None else ORIGIN
    return VGroup(Arrow(o, o + RIGHT, buff=0, color=GREEN_C, stroke_width=6),
                  Arrow(o, o + UP, buff=0, color=RED_C, stroke_width=6))


def apply_matrix(scene, plane, matrix, extra=(), run_time=2.0):
    """Animate the 2x2 matrix as a transformation of the whole plane (and of `extra` mobjects, e.g. the basis
    vectors and any shapes drawn on it). The faded ghost grid stays put. (Plane at the origin.)"""
    grid = _grid(plane)
    scene.play(ApplyMatrix(matrix, grid), *[ApplyMatrix(matrix, m) for m in extra], run_time=run_time)


def matrix_tex(m, color=WHITE, font_size=40):
    """A matrix as a mobject; matrix_tex([[1, 2], [0, 1]]). Color columns with .get_columns()[i].set_color()."""
    return Matrix([[str(x) for x in row] for row in m], element_to_mobject_config={"font_size": font_size}).set_color(color)


def tip_to_tail(scene, v, w, origin=ORIGIN, colors=(A_COL, B_COL), sum_color=KEY_COL, run_time=1.0):
    """Vector addition: draw v and w from the origin, slide w to the tip of v, then draw v + w."""
    o = np.array(origin, float)
    V = Arrow(o, o + np.array([*v, 0]), buff=0, color=colors[0], stroke_width=5)
    W = Arrow(o, o + np.array([*w, 0]), buff=0, color=colors[1], stroke_width=5)
    scene.play(GrowArrow(V), GrowArrow(W), run_time=run_time)
    scene.play(W.animate.shift(np.array([*v, 0])), run_time=run_time)
    S = Arrow(o, o + np.array([v[0] + w[0], v[1] + w[1], 0]), buff=0, color=sum_color, stroke_width=6)
    scene.play(GrowArrow(S), run_time=run_time)
    return VGroup(V, W, S)


def project(scene, v, onto, origin=ORIGIN, color=KEY_COL, run_time=1.0):
    """Projection of vector v onto the direction `onto`: dashed drop line, then the shadow vector."""
    o = np.array(origin, float)
    v3, u = np.array([*v, 0], float), normalize(np.array([*onto, 0], float))
    p = np.dot(v3, u) * u
    drop = DashedLine(o + v3, o + p, color=GREY_B)
    shadow = Arrow(o, o + p, buff=0, color=color, stroke_width=6)
    scene.play(Create(drop), run_time=run_time * 0.6)
    scene.play(GrowArrow(shadow), run_time=run_time)
    return VGroup(drop, shadow)


# ---- More math: complex numbers, rearrangement proofs, curves, optimisation ----
def complex_multiply(scene, plane, z, extra=(), run_time=2.0):
    """Multiplying by the complex number z as a motion of the whole plane: rotate by arg z, scale by |z|.
    plane: a ComplexPlane (call plane.prepare_for_nonlinear_transform() first for curved maps)."""
    scene.play(ApplyComplexFunction(lambda w: w * z, plane), *[ApplyComplexFunction(lambda w: w * z, m) for m in extra],
               run_time=run_time)


def complex_map(scene, plane, f, run_time=3.0):
    """Any complex function f as a deformation of the plane (z^2, e^z, 1/z...)."""
    plane.prepare_for_nonlinear_transform()
    scene.play(ApplyComplexFunction(f, plane), run_time=run_time)


def pythagoras(scene, a=1.2, b=2.0, center=ORIGIN, run_time=1.2):
    """The rearrangement proof of a^2 + b^2 = c^2: four right triangles in an (a+b) square leave c^2 empty,
    then slide to leave a^2 + b^2 empty. Returns VGroup(square, triangles, labels)."""
    s = a + b
    o = np.array(center, float) + np.array([-s / 2, -s / 2, 0])
    P = lambda x, y: o + np.array([x, y, 0])
    big = Square(s).move_to(o + np.array([s / 2, s / 2, 0])).set_stroke(WHITE, 3)
    tri = lambda *pts: Polygon(*[P(*q) for q in pts], fill_color=A_COL, fill_opacity=0.6, stroke_color=WHITE, stroke_width=2)
    T = VGroup(tri((0, 0), (b, 0), (0, a)), tri((b, 0), (s, 0), (s, b)), tri((s, b), (s, s), (a, s)), tri((a, s), (0, s), (0, a)))
    c2 = MathTex("c^2", color=KEY_COL).move_to(P(s / 2, s / 2))
    scene.play(Create(big), LaggedStart(*[DrawBorderThenFill(t) for t in T], lag_ratio=0.2), run_time=run_time)
    scene.play(Write(c2), run_time=0.6)
    # slide (no turning) the triangles into two a-by-b rectangles: the empty space is now a^2 + b^2
    shifts = [np.zeros(3), np.array([0, a, 0]), np.array([-a, -b, 0]), np.array([b, 0, 0])]
    labs = VGroup(MathTex("a^2", color=KEY_COL).move_to(P(b + a / 2, a / 2)), MathTex("b^2", color=KEY_COL).move_to(P(b / 2, a + b / 2)))
    scene.play(FadeOut(c2), *[t.animate.shift(d) for t, d in zip(T, shifts) if np.any(d)], run_time=run_time * 1.5)
    scene.play(Write(labs), run_time=0.6)
    return VGroup(big, T, labs)


def trace_curve(scene, axes_or_none, fx, fy, t_range, color=KEY_COL, run_time=3.0, show_dot=True):
    """A dot drawing a parametric curve (fx(t), fy(t)) as t runs (cycloids, Lissajous figures, orbits, spirals);
    the drawn path stays. Coordinates are axes units if axes are given, else scene units. Returns the path."""
    to = (lambda x, y: axes_or_none.c2p(x, y)) if axes_or_none is not None else (lambda x, y: np.array([x, y, 0]))
    t = ValueTracker(t_range[0])
    dot = always_redraw(lambda: Dot(to(fx(t.get_value()), fy(t.get_value())), color=color, radius=0.07))
    path = TracedPath(dot.get_center, stroke_color=color, stroke_width=3)
    scene.add(path, dot)
    scene.play(t.animate.set_value(t_range[1]), run_time=run_time, rate_func=linear)
    scene.remove(dot)
    if show_dot:
        scene.add(Dot(to(fx(t_range[1]), fy(t_range[1])), color=color, radius=0.07))
    return path


def gradient_descent(scene, axes, f, df, x0, lr=0.3, steps=8, color=KEY_COL, run_time=0.5):
    """A ball rolling downhill on the graph of f in gradient steps (optimisation, training a model), each step
    showing the slope it follows. Returns the ball."""
    x = x0
    ball = Dot(axes.c2p(x, f(x)), radius=0.11, color=color).set_z_index(5)
    scene.play(FadeIn(ball, scale=0.5), run_time=0.3)
    for _ in range(steps):
        slope = df(x)
        d = normalize(axes.c2p(x + 1, f(x) + slope) - axes.c2p(x, f(x)))
        p = axes.c2p(x, f(x))
        tan = Line(p - d * 0.8, p + d * 0.8, color=GREY_B, stroke_width=2)
        nx = x - lr * slope
        path = axes.plot(f, x_range=sorted([x, nx]) if abs(nx - x) > 1e-4 else [x, x + 1e-3])
        if nx < x:
            path = path.reverse_direction() if hasattr(path, "reverse_direction") else path
        scene.play(Create(tan), run_time=run_time * 0.4)
        scene.play(MoveAlongPath(ball, path), FadeOut(tan), run_time=run_time)
        x = nx
    return ball
