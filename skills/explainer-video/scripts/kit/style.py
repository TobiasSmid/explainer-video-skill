"""Colors shared by every helper: one color per object family, the same in every video of a series."""
from manim import *

A_COL, B_COL, KEY_COL, OK_COL, BAD_COL, NOTE_COL = BLUE_C, TEAL_C, YELLOW, GREEN_C, RED_C, ORANGE
SERIES = [BLUE_C, TEAL_C, YELLOW, ORANGE, PURPLE_B, GREEN_C, RED_C, MAROON_B, GOLD_C, PINK]


def series(i):
    """The i-th color of a set of categories (bars, slices, groups), cycling."""
    return SERIES[i % len(SERIES)]


def nudge_clear(label, avoid, direction=UP, step=0.05, tries=40, margin=0.06):
    """Shift `label` along `direction` until its box no longer overlaps any mobject in `avoid`."""
    def hit(m):
        return not (label.get_right()[0] + margin < m.get_left()[0] or label.get_left()[0] - margin > m.get_right()[0]
                    or label.get_top()[1] + margin < m.get_bottom()[1] or label.get_bottom()[1] - margin > m.get_top()[1])
    for _ in range(tries):
        if not any(hit(m) for m in avoid):
            break
        label.shift(normalize(direction) * step)
    return label
