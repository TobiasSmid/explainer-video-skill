"""Effects for any subject: a magnifier inset, notes under parts of a formula, crossing out a wrong idea,
ghost copies, a "pause and think" timer, stamps, a moving highlight box, a chapter map, a pointer cursor."""
from manim import *
from .style import *


def magnify(scene, target_point, at, zoom=3.0, radius=1.2, color=KEY_COL, run_time=1.0):
    """A magnifying-glass inset: what is on screen around target_point, enlarged `zoom` times, shown in a
    circle at `at` and joined to the source by lines (tiny details, small angles, the fine print).
    Returns the group; FadeOut it when done. Pieces that would stick out of the lens are left out."""
    p, q = np.array(target_point, float), np.array(at, float)
    src_r = radius / zoom
    pieces = Group()
    for m in scene.mobjects:
        for leaf in m.family_members_with_points():
            c = leaf.copy().clear_updaters().scale(zoom, about_point=p).shift(q - p)
            corners = [c.get_corner(d) for d in (UL, UR, DL, DR)]
            if all(np.linalg.norm(x - q) <= radius * 0.98 for x in corners):
                pieces.add(c)
            elif max(c.width, c.height) > radius * 4 and isinstance(c, VMobject) and c.get_fill_opacity() == 0:
                # long lines (axes, curves): keep the part inside the lens
                run = []
                for x in [c.point_from_proportion(a) for a in np.linspace(0, 1, 400)] + [None]:
                    if x is not None and np.linalg.norm(x - q) <= radius * 0.97:
                        run.append(x)
                    else:
                        if len(run) > 1:
                            pieces.add(VMobject().set_points_as_corners(run).match_style(c))
                        run = []
    back = Circle(radius=radius, fill_color=BLACK, fill_opacity=1, stroke_width=0).move_to(q)
    lens = Circle(radius=radius, color=color, stroke_width=4).move_to(q)
    ring = Circle(radius=src_r, color=color, stroke_width=3).move_to(p)
    n = rotate_vector(normalize(q - p), PI / 2)
    lines = VGroup(Line(p + n * src_r, q + n * radius, color=color, stroke_width=2),
                   Line(p - n * src_r, q - n * radius, color=color, stroke_width=2))
    g = Group(lines, back, pieces, lens, ring)
    for i, m in enumerate(g):
        m.set_z_index(20 + i)
    scene.play(Create(ring), Create(lines), FadeIn(back), FadeIn(pieces), Create(lens), run_time=run_time)
    return g


def brace_note(part, text, direction=DOWN, color=KEY_COL, font_size=30):
    """A brace under (or beside) a part of a formula with a short note: what this term means.
    Show with Grow: self.play(GrowFromCenter(n[0]), FadeIn(n[1]))."""
    b = Brace(part, direction, color=color, buff=0.08)
    t = Tex(text, font_size=font_size, color=color).next_to(b, direction, buff=0.08)
    return VGroup(b, t)


def strike(scene, mob, color=BAD_COL, run_time=0.5):
    """Cross out a wrong idea with a diagonal line through it (keeps it readable)."""
    line = Line(mob.get_corner(DL) + LEFT * 0.1, mob.get_corner(UR) + RIGHT * 0.1, color=color, stroke_width=5)
    scene.play(Create(line), mob.animate.set_opacity(0.5), run_time=run_time)
    return line


def ghost(mob, opacity=0.25):
    """A faded copy left behind to compare before/after: g = ghost(shape); self.add(g); then change shape."""
    return mob.copy().set_opacity(opacity).set_z_index(mob.z_index - 1)


def ponder(scene, seconds=3.0, text="Pause and think", corner=UR, color=KEY_COL):
    """A "pause and think" card with a timer ring that empties (before revealing an answer)."""
    lab = Tex(text, font_size=30, color=color)
    ring_bg = Circle(radius=0.28, color=GREY_D, stroke_width=6)
    t = ValueTracker(1.0)
    ring = always_redraw(lambda: Arc(radius=0.28, start_angle=PI / 2, angle=TAU * max(t.get_value(), 1e-3),
                                     color=color, stroke_width=6).move_arc_center_to(ring_bg.get_center()))
    card = VGroup(ring_bg, lab).arrange(RIGHT, buff=0.25).to_corner(corner)
    ring_bg.move_to(card[0])
    scene.add(ring)
    scene.play(FadeIn(card), run_time=0.4)
    scene.play(t.animate.set_value(0), run_time=seconds, rate_func=linear)
    scene.remove(ring)
    scene.play(FadeOut(card), run_time=0.3)


def stamp(scene, text, at=ORIGIN, color=OK_COL, angle=0.2, font_size=60):
    """A big stamped verdict that pops in at an angle ("correct!", "contradiction", "QED")."""
    t = Tex(text, font_size=font_size, color=color)
    box = SurroundingRectangle(t, color=color, buff=0.2, stroke_width=5, corner_radius=0.1)
    g = VGroup(box, t).rotate(angle).move_to(at).set_z_index(15)
    scene.play(FadeIn(g, scale=2.2), run_time=0.35, rate_func=rush_into)
    scene.play(g.animate.scale(1.05), run_time=0.15, rate_func=there_and_back)
    return g


class Spotlight(VGroup):
    """A highlight box that slides from one object to the next (walking through parts of a formula,
    lines of a list, cells): box = Spotlight(first); self.play(Create(box)); self.play(box.to(second))."""

    def __init__(self, target, color=KEY_COL, buff=0.12):
        super().__init__()
        self.color, self.buff = color, buff
        self.box = SurroundingRectangle(target, color=color, buff=buff, corner_radius=0.08, stroke_width=4)
        self.add(self.box)

    def to(self, target):
        return Transform(self.box, SurroundingRectangle(target, color=self.color, buff=self.buff, corner_radius=0.08,
                                                        stroke_width=4))


class ChapterMap(VGroup):
    """Dots along the top for the chapters of a video; the current one lights up with its name.
    cm = ChapterMap(["Setup", "Idea", "Proof"]); self.play(FadeIn(cm)); self.play(cm.at(1))"""

    def __init__(self, names, width=6.0, y=3.6, color=KEY_COL, font_size=22):
        super().__init__()
        self.names, self.color, self.fs = names, color, font_size
        n = len(names)
        self.dots = VGroup(*[Dot(radius=0.07, color=GREY_D) for _ in names]).arrange(RIGHT, buff=width / max(n - 1, 1) - 0.14)
        self.dots.move_to([0, y, 0])
        self.line = Line(self.dots[0].get_center(), self.dots[-1].get_center(), color=GREY_D, stroke_width=2).set_z_index(-1)
        self.label = Tex(names[0], font_size=font_size, color=color).next_to(self.dots[0], DOWN, buff=0.12)
        self.add(self.line, self.dots, self.label)
        self.dots[0].set_color(color).scale(1.4)

    def at(self, i):
        anims = [d.animate.set_color(self.color if k <= i else GREY_D).set(width=0.2 if k == i else 0.14)
                 for k, d in enumerate(self.dots)]
        new = Tex(self.names[i], font_size=self.fs, color=self.color).next_to(self.dots[i], DOWN, buff=0.12)
        return AnimationGroup(*anims, Transform(self.label, new))


def cursor(color=WHITE, height=0.45):
    """A mouse-pointer arrow; move it with point_at()."""
    c = Polygon([0, 0, 0], [0, -1, 0], [0.28, -0.75, 0], [0.5, -1.15, 0], [0.62, -1.08, 0], [0.42, -0.7, 0],
                [0.75, -0.7, 0], fill_color=color, fill_opacity=1, stroke_color=BLACK, stroke_width=2)
    return c.scale_to_fit_height(height).set_z_index(30)


def point_at(scene, cur, target, click=True, run_time=0.8, color=KEY_COL):
    """Glide the cursor's tip to `target` (a mobject or a point) and click (a ripple)."""
    p = target.get_center() if isinstance(target, Mobject) else np.array(target, float)
    tip = cur.get_vertices()[0] if hasattr(cur, "get_vertices") else cur.get_corner(UL)
    scene.play(cur.animate.shift(p - tip), run_time=run_time)
    if click:
        scene.play(Broadcast(Circle(radius=0.35, color=color).move_to(p), n_mobs=2, focal_point=p), run_time=0.5)
