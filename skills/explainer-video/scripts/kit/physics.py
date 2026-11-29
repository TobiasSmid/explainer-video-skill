"""Physics and engineering: pendulums, springs, projectiles with traced paths, travelling waves, vector
fields and flow lines, point charges, free-body diagrams, orbits, thin-lens ray diagrams."""
from manim import *
from .style import *


def oscillate(tracker, amplitude, period, damping=0.0, center=0.0):
    """An animation that drives tracker as center + A cos(2 pi t / T) e^(-damping t) for its run_time:
    self.play(oscillate(theta, 0.5, 2.0), run_time=6, rate_func=linear)."""
    class _Osc(Animation):
        def interpolate_mobject(self, alpha):
            t = alpha * self.run_time
            tracker.set_value(center + amplitude * np.cos(TAU * t / period) * np.exp(-damping * t))
    return _Osc(tracker, rate_func=linear)


def pendulum(pivot, length, theta, color=A_COL, bob_radius=0.2, trail=False):
    """A pendulum hanging from `pivot`, at angle theta (ValueTracker, radians from vertical).
    Swing it with oscillate(theta, ...). Returns a self-redrawing VGroup (ceiling, rod, bob)."""
    pv = np.array(pivot, float)
    ceiling = Line(pv + LEFT * 0.6, pv + RIGHT * 0.6, color=GREY_B, stroke_width=4)
    def build():
        a = theta.get_value()
        b = pv + length * np.array([np.sin(a), -np.cos(a), 0])
        return VGroup(Line(pv, b, color=GREY_A, stroke_width=3), Dot(b, radius=bob_radius, color=color))
    return VGroup(ceiling, always_redraw(build))


def spring(start, end, coils=8, width=0.3, color=GREY_A):
    """A zigzag spring between two points."""
    s, e = np.array(start, float), np.array(end, float)
    d = e - s
    L = np.linalg.norm(d)
    u, n = d / L, rotate_vector(d / L, PI / 2)
    pts = [s, s + u * L * 0.1]
    for k in range(coils * 2):
        pts.append(s + u * L * (0.1 + 0.8 * (k + 0.5) / (coils * 2)) + n * width * (1 if k % 2 == 0 else -1) / 2)
    pts += [s + u * L * 0.9, e]
    return VMobject(color=color, stroke_width=3).set_points_as_corners(pts)


def spring_mass(wall_x, y, x, mass_size=0.8, color=A_COL):
    """A wall, a spring and a block whose center is at x (a ValueTracker). Drive with oscillate(x, ...)."""
    wall = VGroup(Line([wall_x, y - 0.8, 0], [wall_x, y + 0.8, 0], color=GREY_B, stroke_width=5))
    floor = Line([wall_x, y - mass_size / 2, 0], [wall_x + 9, y - mass_size / 2, 0], color=GREY_D)
    def build():
        cx = x.get_value()
        block = Square(mass_size, fill_color=color, fill_opacity=0.6, color=color).move_to([cx, y, 0])
        return VGroup(spring([wall_x, y, 0], [cx - mass_size / 2, y, 0]), block)
    return VGroup(wall, floor, always_redraw(build))


def projectile(axes, v0, angle_deg, g=9.8, color=KEY_COL):
    """A ball thrown at speed v0 and angle (axes units: meters). Returns (t_tracker, ball, trace, flight_time):
    add ball and trace, then self.play(t.animate.set_value(flight_time), rate_func=linear, run_time=...)."""
    a = np.radians(angle_deg)
    vx, vy = v0 * np.cos(a), v0 * np.sin(a)
    T = 2 * vy / g
    t = ValueTracker(0)
    ball = always_redraw(lambda: Dot(axes.c2p(vx * t.get_value(), vy * t.get_value() - g * t.get_value() ** 2 / 2),
                                     color=color, radius=0.1))
    trace = TracedPath(ball.get_center, stroke_color=color, stroke_width=3, dissipating_time=None)
    return t, ball, trace, T


def wave(axes, t, amplitude=1.0, wavelength=2.0, speed=1.0, color=A_COL, x_range=None):
    """A travelling sine wave y = A sin(2 pi (x - v t) / lambda); animate t (a ValueTracker)."""
    xr = x_range or axes.x_range[:2]
    return always_redraw(lambda: axes.plot(lambda x: amplitude * np.sin(TAU * (x - speed * t.get_value()) / wavelength),
                                           x_range=xr, color=color))


def field(func, x_range=(-7, 7, 0.6), y_range=(-4, 4, 0.6), length=0.45):
    """Arrows showing a vector field func(point) -> vector (forces, velocities, gradients)."""
    return ArrowVectorField(func, x_range=list(x_range), y_range=list(y_range),
                            length_func=lambda n: length * np.tanh(n))


def flow(func, x_range=(-7, 7, 0.5), y_range=(-4, 4, 0.5), color=A_COL):
    """Flowing stream lines of a field; after adding: lines.start_animation(warm_up=False, flow_speed=1.5),
    then self.wait(...)."""
    return StreamLines(func, x_range=list(x_range), y_range=list(y_range), stroke_width=2, max_anchors_per_line=30,
                       colors=[color, KEY_COL])


def coulomb(charges):
    """The electric field of point charges [(q, (x, y)), ...] as a function for field()/flow()."""
    def f(p):
        v = np.zeros(3)
        for q, (x, y) in charges:
            r = p - np.array([x, y, 0])
            d = max(np.linalg.norm(r), 0.3)
            v += q * r / d ** 3
        return v
    return f


def charge_dots(charges, radius=0.25):
    """Red + and blue - discs for point charges [(q, (x, y)), ...]."""
    g = VGroup()
    for q, (x, y) in charges:
        col = RED_C if q > 0 else BLUE_C
        g.add(VGroup(Circle(radius=radius, fill_color=col, fill_opacity=1, stroke_width=0),
                     MathTex("+" if q > 0 else "-", font_size=36)).move_to([x, y, 0]))
    return g


def forces(body, items, scale=1.0, font_size=30):
    """A free-body diagram: arrows from the body's center. items: [(vector (x, y), "F_g", color), ...]."""
    c = body.get_center()
    g = VGroup()
    for (vx, vy), name, col in items:
        v = np.array([vx, vy, 0]) * scale
        a = Arrow(c, c + v, buff=0, color=col, stroke_width=5, max_tip_length_to_length_ratio=0.2)
        g.add(VGroup(a, MathTex(name, color=col, font_size=font_size).next_to(a.get_end(), normalize(v), buff=0.1)))
    return g


def orbit(mob, center, period, scene=None):
    """Keep `mob` circling `center` (one turn per `period` seconds) while the scene runs; remove with
    mob.clear_updaters()."""
    c = np.array(center, float)
    mob.add_updater(lambda m, dt: m.rotate(TAU * dt / period, about_point=c))
    return mob


def lens_diagram(f=2.0, obj_x=-5.0, obj_h=1.2, color=KEY_COL, axis_len=13):
    """A thin converging lens at the origin with focal length f, an object arrow at obj_x and the three
    principal rays to the image (real or virtual). Returns VGroup(axis, lens, foci, object, rays, image)."""
    axis = Line(LEFT * axis_len / 2, RIGHT * axis_len / 2, color=GREY_D)
    lens = DoubleArrow(DOWN * 2, UP * 2, buff=0, color=A_COL, stroke_width=4, tip_length=0.2)
    foci = VGroup(*[VGroup(Dot([s * f, 0, 0], radius=0.05), MathTex("F", font_size=26).next_to([s * f, 0, 0], DOWN, buff=0.1))
                    for s in (-1, 1)])
    do = -obj_x
    di = 1 / (1 / f - 1 / do) if abs(do - f) > 1e-6 else 1e6
    hi = -obj_h * di / do
    top, img_top = np.array([obj_x, obj_h, 0]), np.array([di, hi, 0])
    obj = Arrow([obj_x, 0, 0], top, buff=0, color=GREEN_C, stroke_width=5)
    img = Arrow([di, 0, 0], img_top, buff=0, color=RED_C, stroke_width=5)
    far = axis_len / 2
    def ray(p1, p2):
        d = normalize(p2 - p1)
        return Line(p1, p1 + d * 20, color=color, stroke_width=2)
    rays = VGroup(
        VGroup(Line(top, [0, obj_h, 0], color=color, stroke_width=2), ray(np.array([0, obj_h, 0]), np.array([f, 0, 0]))),
        ray(top, ORIGIN),
        VGroup(Line(top, [0, hi, 0], color=color, stroke_width=2), Line([0, hi, 0], [far, hi, 0], color=color, stroke_width=2)))
    for r in rays.family_members_with_points():
        r.put_start_and_end_on(r.get_start(), _clip(r.get_start(), r.get_end(), axis_len / 2, 3.7))
    return VGroup(axis, lens, foci, obj, rays, img)


def _clip(a, b, hw, hh):
    """End point b pulled back so the segment a->b stays inside |x| <= hw, |y| <= hh."""
    d = b - a
    t = 1.0
    for i, lim in ((0, hw), (1, hh)):
        if abs(b[i]) > lim and abs(d[i]) > 1e-9:
            t = min(t, (np.sign(d[i]) * lim - a[i]) / d[i])
    return a + d * max(t, 0.0)


def refraction(n1, n2, theta, length=3.0, color=KEY_COL):
    """Light crossing a boundary (y = 0) from medium n1 (top) into n2 (bottom): incident, reflected and
    refracted rays with the normal and angle arcs (Snell's law; total internal reflection when it happens).
    theta: a ValueTracker for the incidence angle (radians). Returns a self-redrawing VGroup plus the media."""
    media = VGroup(Rectangle(width=12, height=3.6, fill_color=BLUE_E, fill_opacity=0.25 * min(n1, 2), stroke_width=0).shift(UP * 1.8),
                   Rectangle(width=12, height=3.6, fill_color=BLUE_E, fill_opacity=0.25 * min(n2, 2), stroke_width=0).shift(DOWN * 1.8),
                   DashedLine(UP * 3, DOWN * 3, color=GREY_B, stroke_width=2),
                   MathTex(f"n_1 = {n1}", font_size=30).move_to([4.5, 1.5, 0]),
                   MathTex(f"n_2 = {n2}", font_size=30).move_to([4.5, -1.5, 0]))
    def build():
        a = theta.get_value()
        inc = Line(length * np.array([-np.sin(a), np.cos(a), 0]), ORIGIN, color=color, stroke_width=4)
        g = VGroup(inc, Arc(radius=0.7, start_angle=PI / 2, angle=a, color=color))
        s = n1 * np.sin(a) / n2
        refl_op = 0.25 if abs(s) <= 1 else 1.0
        g.add(Line(ORIGIN, length * np.array([np.sin(a), np.cos(a), 0]), color=color, stroke_width=3, stroke_opacity=refl_op))
        if abs(s) <= 1:
            b = np.arcsin(s)
            g.add(Line(ORIGIN, length * np.array([np.sin(b), -np.cos(b), 0]), color=color, stroke_width=4),
                  Arc(radius=0.7, start_angle=-PI / 2, angle=b, color=B_COL))
        return g
    return media, always_redraw(build)


class GasBox(VGroup):
    """Particles bouncing around in a box (gases, diffusion, temperature as speed, Brownian motion).
    box = GasBox(40); self.add(box); box.start(); self.wait(3); box.stop(). box.heat(1.5) speeds them up."""

    def __init__(self, n=40, width=5.0, height=3.5, speed=1.5, color=A_COL, seed=2, radius=0.06):
        super().__init__()
        rng = np.random.default_rng(seed)
        self.frame = Rectangle(width=width, height=height, color=GREY_B)
        self.w, self.h = width / 2 - radius, height / 2 - radius
        self.dots = VGroup(*[Dot(radius=radius, color=color).move_to([rng.uniform(-self.w, self.w), rng.uniform(-self.h, self.h), 0])
                             for _ in range(n)])
        self.vel = [rotate_vector(RIGHT, rng.uniform(0, TAU)) * speed * rng.uniform(0.5, 1.5) for _ in range(n)]
        self.add(self.frame, self.dots)

    def _step(self, m, dt):
        c = self.frame.get_center()
        for d, v in zip(self.dots, self.vel):
            p = d.get_center() + v * dt - c
            for i, lim in ((0, self.w), (1, self.h)):
                if abs(p[i]) > lim:
                    v[i] *= -1
                    p[i] = np.sign(p[i]) * lim
            d.move_to(c + p)

    def start(self):
        self.dots.add_updater(self._step)

    def stop(self):
        self.dots.clear_updaters()

    def heat(self, factor):
        self.vel = [v * factor for v in self.vel]


def circuit(parts=("battery", "resistor", "bulb"), width=6.0, height=3.5, color=GREY_A):
    """A simple loop circuit with parts on its sides ("battery", "resistor", "bulb", "switch").
    Run current with flow_current(). Returns VGroup(wires, parts) with .loop (the path electrons follow)."""
    W, H = width / 2, height / 2
    corners = [np.array(p) for p in ([-W, -H, 0], [-W, H, 0], [W, H, 0], [W, -H, 0])]
    loop = Polygon(*corners, color=color, stroke_width=3)
    sides = [(corners[0], corners[1]), (corners[1], corners[2]), (corners[2], corners[3]), (corners[3], corners[0])]
    comps = VGroup()
    for k, name in enumerate(parts):
        a, b = sides[k % 4]
        mid, d = (a + b) / 2, normalize(b - a)
        n = rotate_vector(d, PI / 2)
        gap = Line(mid - d * 0.5, mid + d * 0.5, color=BLACK, stroke_width=10)
        if name == "battery":
            sym = VGroup(Line(mid - d * 0.12 + n * 0.45, mid - d * 0.12 - n * 0.45, color=color, stroke_width=4),
                         Line(mid + d * 0.12 + n * 0.22, mid + d * 0.12 - n * 0.22, color=color, stroke_width=7),
                         Line(mid - d * 0.5, mid - d * 0.12, color=color, stroke_width=3),
                         Line(mid + d * 0.12, mid + d * 0.5, color=color, stroke_width=3))
        elif name == "resistor":
            pts = [mid - d * 0.5] + [mid - d * 0.5 + d * (k2 + 0.5) / 6 + n * (0.2 if k2 % 2 == 0 else -0.2) for k2 in range(6)] + [mid + d * 0.5]
            sym = VMobject(color=color, stroke_width=3).set_points_as_corners(pts)
        elif name == "bulb":
            bulb = Circle(radius=0.38, color=color, stroke_width=3).move_to(mid)
            sym = VGroup(bulb, Line(bulb.point_at_angle(PI * 0.75), bulb.point_at_angle(-PI * 0.25), color=color, stroke_width=2),
                         Line(bulb.point_at_angle(PI * 0.25), bulb.point_at_angle(-PI * 0.75), color=color, stroke_width=2))
            sym.bulb = bulb
        else:  # switch
            sym = VGroup(Dot(mid - d * 0.4, radius=0.06), Dot(mid + d * 0.4, radius=0.06),
                         Line(mid - d * 0.4, mid + d * 0.3 + n * 0.3, color=color, stroke_width=3))
        sym.kind = name
        comps.add(VGroup(gap, sym))
    g = VGroup(loop, comps)
    g.loop = loop
    return g


def flow_current(scene, circ, seconds=3.0, n=16, color=KEY_COL, light_bulbs=True):
    """Electrons (dots) stream around the loop; bulbs glow while the current runs."""
    loop = circ.loop
    t = ValueTracker(0)
    dots = always_redraw(lambda: VGroup(*[Dot(loop.point_from_proportion((k / n + t.get_value()) % 1), radius=0.05, color=color)
                                          for k in range(n)]))
    glows = [VGroup(*[Circle(radius=0.38 + 0.12 * i, color=YELLOW, stroke_width=0, fill_opacity=0.18).move_to(c[1].bulb)
                      for i in range(3)]) for c in circ[1] if getattr(c[1], "kind", "") == "bulb"] if light_bulbs else []
    scene.add(dots)
    scene.play(*[FadeIn(gl) for gl in glows], t.animate.set_value(seconds / 4), run_time=seconds, rate_func=linear)
    scene.remove(dots)
    return VGroup(*glows)
