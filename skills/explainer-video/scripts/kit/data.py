"""Probability, statistics and data: populations of people, samples falling into a histogram, live bar
charts, coins, normal curves with shaded tails, probability trees, pie and line charts."""
from manim import *
from .style import *


def person(color=GREY_B, height=0.5):
    """A simple person icon (head + shoulders)."""
    head = Circle(radius=0.17, fill_color=color, fill_opacity=1, stroke_width=0).shift(UP * 0.27)
    body = AnnularSector(inner_radius=0, outer_radius=0.3, angle=PI, start_angle=0,
                         fill_color=color, fill_opacity=1, stroke_width=0).shift(DOWN * 0.27)
    return VGroup(head, body).scale_to_fit_height(height)


def population(n, cols=None, icon_height=0.42, color=GREY_B, buff=0.12):
    """n person icons in a grid (Bayes, rates, "1 in 100"). Color groups with mark()."""
    cols = cols or int(np.ceil(np.sqrt(n * 2)))
    return VGroup(*[person(color, icon_height) for _ in range(n)]).arrange_in_grid(cols=cols, buff=buff)


def mark(scene, group, indices, color=KEY_COL, run_time=1.0):
    """Color the members at `indices` of a group (people, dots, cells) in a quick cascade."""
    scene.play(LaggedStart(*[group[i].animate.set_color(color) for i in indices], lag_ratio=0.03), run_time=run_time)


def histogram_axes(bins, max_count, width=8, height=4, labels=None):
    """Axes for counts per bin; returns (axes, bin label group)."""
    ax = Axes(x_range=[0, len(bins), 1], y_range=[0, max_count, max(1, max_count // 5)], x_length=width,
              y_length=height, tips=False, axis_config={"color": GREY_B, "include_ticks": False})
    labs = VGroup(*[MathTex(str(b if labels is None else labels[i]), font_size=26).next_to(ax.c2p(i + 0.5, 0), DOWN, buff=0.15)
                    for i, b in enumerate(bins)])
    return ax, labs


def drop_samples(scene, axes, bin_of, samples, color=A_COL, per_wave=10, run_time=0.6, radius=None):
    """Samples fall from above into their bin and stack up (a histogram building itself: the law of large
    numbers, the central limit theorem). bin_of(sample) -> bin index. Returns the dots."""
    counts, dots = {}, VGroup()
    unit_h = abs(axes.c2p(0, 1)[1] - axes.c2p(0, 0)[1])
    r = radius or min(0.12, unit_h * 0.45, abs(axes.c2p(1, 0)[0] - axes.c2p(0, 0)[0]) * 0.3)
    for s0 in range(0, len(samples), per_wave):
        wave = []
        for s in samples[s0:s0 + per_wave]:
            b = bin_of(s)
            counts[b] = counts.get(b, 0) + 1
            target = axes.c2p(b + 0.5, counts[b] - 0.5)
            d = Dot(target + UP * 4, radius=r, color=color)
            dots.add(d)
            wave.append(d.animate.move_to(target))
        scene.play(LaggedStart(*wave, lag_ratio=0.1), run_time=run_time)
    return dots


def _nice_step(top):
    raw = top / 5
    mag = 10 ** np.floor(np.log10(raw)) if raw > 0 else 1
    return min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=raw)


def bars(values, labels=None, y_max=None, colors=None, width=7, height=4):
    """A bar chart with round axis numbers; change it live with set_bars(). values: list of numbers."""
    top = y_max or max(values) * 1.2
    step = _nice_step(top)
    top = step * np.ceil(top / step)
    places = 0 if float(step).is_integer() else 1
    return BarChart(values, bar_names=labels, y_range=[0, top, step],
                    bar_colors=colors or [series(i) for i in range(len(values))], x_length=width, y_length=height,
                    x_axis_config={"font_size": 30},
                    y_axis_config={"font_size": 24, "decimal_number_config": {"num_decimal_places": places}})


def set_bars(scene, chart, values, run_time=1.0):
    scene.play(chart.animate.change_bar_values(values), run_time=run_time)


def coins(results, radius=0.32):
    """A row of coins showing "H"/"T" (or any one-letter results). Flip them in with flip_coins()."""
    row = VGroup()
    for r in results:
        col = KEY_COL if r == "H" else GREY_B
        row.add(VGroup(Circle(radius=radius, fill_color=col, fill_opacity=0.25, stroke_color=col, stroke_width=3),
                       MathTex(r, font_size=34, color=col)))
    return row.arrange(RIGHT, buff=0.15)


def flip_coins(scene, row, lag=0.15, run_time=1.5):
    """Coins appear one by one, each with a flip (it opens up from edge-on)."""
    for c in row:
        c.generate_target()
        c.stretch(0.02, 0)
    scene.add(row)
    scene.play(LaggedStart(*[MoveToTarget(c) for c in row], lag_ratio=lag), run_time=run_time)


def normal_curve(axes, mu=0, sigma=1, color=A_COL):
    f = lambda x: np.exp(-((x - mu) ** 2) / (2 * sigma ** 2)) / (sigma * np.sqrt(TAU))
    return axes.plot(f, color=color), f


def prob_tree(first, second, root_pos=LEFT * 5, dx=3.2, dy1=1.6, dy2=0.8, font_size=28):
    """A two-level probability tree. first = [("D", "0.01"), ("\\neg D", "0.99")];
    second = [[("+", "0.9"), ("-", "0.1")], [("+", "0.08"), ("-", "0.92")]] (one list per first branch).
    Returns VGroup(level1, level2); each branch is VGroup(line, prob label, outcome label)."""
    root = np.array(root_pos, float)
    l1, l2 = VGroup(), VGroup()
    n1 = len(first)
    for i, (name, p) in enumerate(first):
        end = root + RIGHT * dx + UP * dy1 * ((n1 - 1) / 2 - i)
        line = Line(root, end, color=GREY_B)
        b = VGroup(line, MathTex(p, font_size=font_size - 4, color=GREY_B).move_to(line.get_center() + UP * 0.25),
                   MathTex(name, font_size=font_size).next_to(end, RIGHT, buff=0.1))
        l1.add(b)
        n2 = len(second[i])
        start = b[2].get_right() + RIGHT * 0.1
        for j, (name2, p2) in enumerate(second[i]):
            end2 = start + RIGHT * dx + UP * dy2 * ((n2 - 1) / 2 - j)
            ln = Line(start, end2, color=GREY_B)
            l2.add(VGroup(ln, MathTex(p2, font_size=font_size - 6, color=GREY_B).move_to(ln.get_center() + UP * 0.2),
                          MathTex(name2, font_size=font_size).next_to(end2, RIGHT, buff=0.1)))
    return VGroup(l1, l2)


def grow_tree(scene, tree, run_time=0.6):
    for level in tree:
        scene.play(LaggedStart(*[AnimationGroup(Create(b[0]), FadeIn(b[1]), FadeIn(b[2])) for b in level], lag_ratio=0.2),
                   run_time=run_time * len(level) / 2 + 0.3)


def pie_chart(values, labels=None, radius=1.8, colors=None, font_size=26):
    """Slices proportional to values, with labels outside. Returns VGroup(slices, labels)."""
    total = float(sum(values))
    slices, labs, a = VGroup(), VGroup(), PI / 2
    for i, v in enumerate(values):
        ang = TAU * v / total
        s = AnnularSector(inner_radius=0, outer_radius=radius, angle=-ang, start_angle=a,
                          fill_color=(colors or SERIES)[i % len(colors or SERIES)], fill_opacity=0.8,
                          stroke_color=BLACK, stroke_width=2)
        slices.add(s)
        if labels:
            mid = a - ang / 2
            labs.add(Tex(labels[i], font_size=font_size).move_to(np.array([np.cos(mid), np.sin(mid), 0]) * (radius + 0.55)))
        a -= ang
    return VGroup(slices, labs)


def line_chart(axes, xs, ys, color=A_COL):
    """Points joined by lines on axes (a time series); draw with Create()."""
    return axes.plot_line_graph(xs, ys, line_color=color, vertex_dot_radius=0.05, vertex_dot_style={"color": color})


def heatmap(matrix, row_labels=None, col_labels=None, cell=0.6, low=BLUE_E, high=YELLOW, show_values=True, font_size=22):
    """A grid of colored cells, color = value (attention weights, correlations, confusion matrices,
    probabilities, temperatures). Returns VGroup(cells, labels); cells[r][c] is VGroup(square, value)."""
    M = np.array(matrix, float)
    lo, hi = M.min(), M.max()
    cells = VGroup()
    for r, row in enumerate(M):
        rg = VGroup()
        for c, v in enumerate(row):
            a = 0 if hi == lo else (v - lo) / (hi - lo)
            sq = Square(cell, stroke_color=BLACK, stroke_width=1, fill_color=interpolate_color(low, high, a), fill_opacity=1)
            g = VGroup(sq)
            if show_values:
                g.add(MathTex(f"{v:g}", font_size=font_size, color=BLACK if a > 0.6 else WHITE).move_to(sq))
            rg.add(g)
        cells.add(rg.arrange(RIGHT, buff=0))
    cells.arrange(DOWN, buff=0)
    labs = VGroup()
    if row_labels:
        labs.add(*[MathTex(l, font_size=font_size + 4).next_to(cells[r], LEFT, buff=0.15) for r, l in enumerate(row_labels)])
    if col_labels:
        labs.add(*[MathTex(l, font_size=font_size + 4).next_to(cells[0][c], UP, buff=0.15) for c, l in enumerate(col_labels)])
    return VGroup(cells, labs)


def live_bars(trackers, labels, colors=None, max_value=10.0, height=3.0, width=0.6, gap=0.5, font_size=26):
    """Bars whose heights follow ValueTrackers (energy bars KE/PE, populations, account balances): animate
    the trackers and the bars move. Returns a VGroup with the base line, the bars and their labels."""
    base = Line(LEFT * (len(trackers) * (width + gap)) / 2, RIGHT * (len(trackers) * (width + gap)) / 2, color=GREY_B)
    def bar(k):  # placed from the base line every frame, so the whole chart can be moved
        h = max(1e-3, height * trackers[k].get_value() / max_value)
        x = base.get_left()[0] + gap / 2 + width / 2 + k * (width + gap)
        return Rectangle(width=width, height=h, fill_color=(colors or SERIES)[k % len(colors or SERIES)], fill_opacity=0.8,
                         stroke_width=0).move_to([x, base.get_y() + h / 2, 0])
    xs = [base.get_left()[0] + gap / 2 + width / 2 + k * (width + gap) for k in range(len(trackers))]
    bars_ = VGroup(*[always_redraw(lambda k=k: bar(k)) for k in range(len(trackers))])
    labs = VGroup(*[Tex(l, font_size=font_size).move_to([xs[k], base.get_y() - 0.3, 0]) for k, l in enumerate(labels)])
    return VGroup(base, bars_, labs)


def regression(scene, axes, points, color=A_COL, line_color=KEY_COL, run_time=1.5, residuals=True):
    """Scatter points, then a line that swings from flat into the least-squares fit, with residuals
    (statistics, machine learning). Returns VGroup(dots, line, residual lines)."""
    xs, ys = np.array([p[0] for p in points], float), np.array([p[1] for p in points], float)
    m, c = np.polyfit(xs, ys, 1)
    dots = VGroup(*[Dot(axes.c2p(x, y), color=color, radius=0.07) for x, y in points])
    scene.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in dots], lag_ratio=0.08), run_time=1.0)
    slope, icpt = ValueTracker(0.0), ValueTracker(float(ys.mean()))
    x0, x1 = axes.x_range[0], axes.x_range[1]
    line = always_redraw(lambda: Line(axes.c2p(x0, icpt.get_value() + slope.get_value() * x0),
                                      axes.c2p(x1, icpt.get_value() + slope.get_value() * x1), color=line_color, stroke_width=4))
    res = always_redraw(lambda: VGroup(*[DashedLine(axes.c2p(x, y), axes.c2p(x, icpt.get_value() + slope.get_value() * x),
                                                    color=GREY_B, stroke_width=1.5) for x, y in points]) if residuals else VGroup())
    scene.add(res, line)
    scene.play(slope.animate.set_value(m), icpt.animate.set_value(c), run_time=run_time)
    return VGroup(dots, line, res)
