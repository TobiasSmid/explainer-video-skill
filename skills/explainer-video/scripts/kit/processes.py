"""Processes, life sciences, history and economics: cycles, DNA, timelines, supply and demand."""
from manim import *
from .style import *


def cycle(steps, radius=2.6, width=2.4, font_size=26, color=GREY_B):
    """Boxes around a circle joined by curved arrows (water cycle, cell cycle, Krebs cycle, business cycle).
    Returns VGroup(boxes, arrows) like flowchart(), so walk() lights it up step by step."""
    n = len(steps)
    boxes = VGroup()
    for k, s in enumerate(steps):
        t = Tex(s, font_size=font_size)
        if t.width > width - 0.3:
            t.scale_to_fit_width(width - 0.3)
        a = PI / 2 - TAU * k / n
        boxes.add(VGroup(RoundedRectangle(corner_radius=0.12, width=width, height=max(0.8, t.height + 0.35), color=color,
                                          stroke_width=2, fill_color=BLACK, fill_opacity=1), t)
                  .move_to(radius * np.array([np.cos(a) * 1.35, np.sin(a), 0])))
    arrows = VGroup()
    for k in range(n):
        a, b = boxes[k], boxes[(k + 1) % n]
        p, q = a.get_center(), b.get_center()
        start = a[0].get_boundary_point(normalize(q - p))
        end = b[0].get_boundary_point(normalize(p - q))
        arrows.add(CurvedArrow(start, end, angle=-TAU / (n * 1.6), color=color, stroke_width=3, tip_length=0.18))
    return VGroup(boxes, arrows)


def dna(sequence, rung=0.5, color_a=A_COL, color_b=B_COL):
    """A straightened DNA ladder: two backbones and colored base pairs for `sequence` (e.g. "ATGCGT").
    Pull it apart with unzip(). Returns VGroup(top_strand, bottom_strand), each VGroup of (base, bar)."""
    pair = {"A": "T", "T": "A", "G": "C", "C": "G"}
    col = {"A": RED_C, "T": BLUE_C, "G": GREEN_C, "C": YELLOW}
    top, bot = VGroup(), VGroup()
    for i, b in enumerate(sequence):
        x = (i - (len(sequence) - 1) / 2) * rung * 1.4
        for strand, base, y, sgn in ((top, b, 0.9, -1), (bot, pair[b], -0.9, 1)):
            bar = Line([x, y, 0], [x, sgn * 0.05, 0], color=col[base], stroke_width=8)
            lab = Text(base, font_size=22).next_to(bar, UP if sgn < 0 else DOWN, buff=0.08)
            strand.add(VGroup(bar, lab))
    top.add(Line(top[0][0].get_start() + LEFT * 0.3, top[-1][0].get_start() + RIGHT * 0.3, color=color_a, stroke_width=6))
    bot.add(Line(bot[0][0].get_start() + LEFT * 0.3, bot[-1][0].get_start() + RIGHT * 0.3, color=color_b, stroke_width=6))
    return VGroup(top, bot)


def unzip(scene, helix, gap=1.2, run_time=1.5):
    """The two strands separate, base by base."""
    top, bot = helix
    scene.play(LaggedStart(*[AnimationGroup(t.animate.shift(UP * gap / 2), b.animate.shift(DOWN * gap / 2))
                             for t, b in zip(top[:-1], bot[:-1])], lag_ratio=0.15),
               top[-1].animate.shift(UP * gap / 2), bot[-1].animate.shift(DOWN * gap / 2), run_time=run_time)


def timeline(events, start, end, length=12, font_size=24, color=GREY_B):
    """A horizontal timeline with events [(year, "label"), ...], labels alternating above and below.
    Returns VGroup(line, events); each event is VGroup(tick, year, label). Show with drop_events()."""
    line = NumberLine(x_range=[start, end, max(1, (end - start) // 10)], length=length, color=color,
                      include_tip=True, include_numbers=False)
    evs = VGroup()
    for k, (year, label) in enumerate(events):
        p = line.n2p(year)
        up = 1 if k % 2 == 0 else -1
        tick = Line(p, p + UP * up * 0.6, color=KEY_COL, stroke_width=3)
        yr = Tex(str(year), font_size=font_size - 2, color=KEY_COL).next_to(tick, UP if up > 0 else DOWN, buff=0.06)
        lab = Tex(label, font_size=font_size).next_to(yr, UP if up > 0 else DOWN, buff=0.06)
        evs.add(VGroup(tick, yr, lab))
    return VGroup(line, evs)


def drop_events(scene, tl, marks=None, run_time=0.6):
    """Events appear one at a time, each on its bookmark."""
    for k, e in enumerate(tl[1]):
        if marks and k < len(marks) and marks[k]:
            scene.wait_until_bookmark(marks[k])
        scene.play(Create(e[0]), FadeIn(e[1], shift=DOWN * 0.2), FadeIn(e[2], shift=DOWN * 0.2),
                   Flash(e[0].get_start(), color=KEY_COL, flash_radius=0.25), run_time=run_time)


def market(axes, demand, supply, d_color=A_COL, s_color=OK_COL):
    """Supply and demand on axes (quantity x, price y). demand and supply are ValueTrackers for the price
    intercepts: demand P = d - Q, supply P = s + Q. Animate a tracker to shift a curve; the equilibrium
    point and its dashed guides follow. Returns a self-redrawing VGroup."""
    def build():
        d, s = demand.get_value(), supply.get_value()
        q = (d - s) / 2
        p = s + q
        x1 = axes.x_range[1]
        g = VGroup(axes.plot(lambda x: d - x, x_range=[0, min(d, x1)], color=d_color),
                   axes.plot(lambda x: s + x, x_range=[0, min(x1, axes.y_range[1] - s)], color=s_color))
        if q > 0:
            e = axes.c2p(q, p)
            g.add(DashedLine(axes.c2p(q, 0), e, color=GREY_B), DashedLine(axes.c2p(0, p), e, color=GREY_B),
                  Dot(e, color=KEY_COL))
        return g
    return always_redraw(build)


def layers(names, width=6.0, height=0.7, colors=None, font_size=28, taper=0.0):
    """Stacked layers, top first (the OSI model, Earth's layers, levels of abstraction, a food pyramid with
    taper > 0). Peel or highlight them one at a time (Indicate, focus(), shift out)."""
    g = VGroup()
    for k, n in enumerate(names):
        w = width * (1 - taper * (1 - k / max(len(names) - 1, 1))) if taper else width
        col = (colors or SERIES)[k % len(colors or SERIES)]
        g.add(VGroup(RoundedRectangle(corner_radius=0.08, width=w, height=height, fill_color=col, fill_opacity=0.35,
                                      stroke_color=col, stroke_width=2), Tex(n, font_size=font_size)))
    for b in g:
        b[1].move_to(b[0])
    return g.arrange(DOWN, buff=0.08)


class Balance(VGroup):
    """A balance scale that tips toward the heavier side (equations, comparing quantities, equilibrium,
    weighing arguments). b = Balance(); self.add(b); b.put(self, mob, "left"); tip it with
    self.play(b.tilt.animate.set_value(-0.2)) (negative: the left pan goes down). Loads ride in their pans."""

    def __init__(self, width=5.0, color=GREY_A):
        super().__init__()
        self.tilt = ValueTracker(0.0)
        self.W, self.color = width / 2, color
        self.post = VGroup(Line(DOWN * 2, UP * 0.6, color=color, stroke_width=5),
                           Polygon([-0.6, -2.1, 0], [0.6, -2.1, 0], [0, -1.8, 0], color=color, fill_opacity=1))
        self.loads = {"left": VGroup(), "right": VGroup()}
        self.beam = always_redraw(self._beam)
        self.add(self.post, self.beam, self.loads["left"], self.loads["right"])

    def _ends(self):
        a, top = self.tilt.get_value(), self.post[0].get_end()
        return {"left": top + np.array([-self.W * np.cos(a), self.W * np.sin(a), 0]),
                "right": top + np.array([self.W * np.cos(a), -self.W * np.sin(a), 0])}

    def _pan_bottom(self, side):
        return self._ends()[side] + DOWN * 1.9

    def _beam(self):
        e = self._ends()
        g = VGroup(Line(e["left"], e["right"], color=self.color, stroke_width=5))
        for side, p in e.items():
            pan = Arc(radius=0.7, start_angle=PI, angle=PI, color=self.color, stroke_width=4).move_to(p + DOWN * 1.55)
            g.add(Line(p, pan.get_start(), color=GREY_B, stroke_width=1.5), Line(p, pan.get_end(), color=GREY_B, stroke_width=1.5), pan)
        for side, load in self.loads.items():
            if len(load):
                load.move_to(self._pan_bottom(side) + UP * (load.height / 2 + 0.05))
        return g

    def put(self, scene, mob, side="left", run_time=0.6):
        load = self.loads[side]
        load.add(mob)
        load.arrange(RIGHT, buff=0.08, aligned_edge=DOWN)
        load.move_to(self._pan_bottom(side) + UP * (load.height / 2 + 0.05))
        scene.play(FadeIn(mob, shift=DOWN * 0.5), run_time=run_time)


def quadrants(labels, x_label="", y_label="", size=5.0, font_size=28, colors=None):
    """A 2x2 grid (SWOT, urgent/important, a game-theory payoff matrix, risk maps). labels: [TL, TR, BL, BR].
    Returns VGroup(boxes, axis labels); boxes[i] is VGroup(square, text)."""
    s = size / 2
    boxes = VGroup()
    for k, (dx, dy) in enumerate([(-1, 1), (1, 1), (-1, -1), (1, -1)]):
        col = (colors or [A_COL, B_COL, NOTE_COL, KEY_COL])[k]
        sq = Square(s, fill_color=col, fill_opacity=0.18, stroke_color=col, stroke_width=2).move_to([dx * s / 2, dy * s / 2, 0])
        t = Tex(labels[k], font_size=font_size)
        if t.width > s - 0.3:
            t.scale_to_fit_width(s - 0.3)
        boxes.add(VGroup(sq, t.move_to(sq)))
    axl = VGroup()
    if x_label:
        axl.add(Tex(x_label, font_size=font_size - 2, color=GREY_B).next_to(boxes, DOWN, buff=0.2))
    if y_label:
        axl.add(Tex(y_label, font_size=font_size - 2, color=GREY_B).rotate(PI / 2).next_to(boxes, LEFT, buff=0.2))
    return VGroup(boxes, axl)
