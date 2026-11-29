"""3D: surfaces, solids, a slowly turning camera. Use with the Explainer3D scene class."""
from manim import *
from .style import *


def surface(axes, f, u_range=(-3, 3), v_range=(-3, 3), resolution=24, colors=(BLUE_D, TEAL_C, YELLOW)):
    """The graph z = f(x, y) on ThreeDAxes, colored by height."""
    s = Surface(lambda u, v: axes.c2p(u, v, f(u, v)), u_range=list(u_range), v_range=list(v_range),
                resolution=(resolution, resolution), fill_opacity=0.8, stroke_width=0.3, stroke_color=GREY_D)
    s.set_fill_by_value(axes=axes, colorscale=list(colors), axis=2)
    return s


def turn_camera(scene, rate=0.15):
    """Start a slow camera turn around the scene (stop with scene.stop_ambient_camera_rotation())."""
    scene.begin_ambient_camera_rotation(rate=rate)
