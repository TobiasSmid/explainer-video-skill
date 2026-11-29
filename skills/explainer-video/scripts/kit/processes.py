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
