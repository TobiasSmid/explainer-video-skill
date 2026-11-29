"""The animation library: one module per kind of topic. Everything is loaded by `from explainer_lib import *`.
See references/catalog.md for what to use when."""
from .style import *
from .text import *
from .mathviz import *
from .data import *
from .cs import *
from .physics import *
from .chemistry import *
from .processes import *
from .threed import *
from .effects import *
from .discrete import *


def kit_index(module=None):
    """Print every helper in the library with the first line of its docstring, grouped by module:
    python3 -c "import explainer_lib as e; e.kit_index()"   (or kit_index("physics") for one module)."""
    import importlib, inspect
    mods = ["text", "effects", "mathviz", "discrete", "data", "cs", "physics", "chemistry", "processes", "threed"]
    for name in ([module] if module else mods):
        m = importlib.import_module(f"kit.{name}")
        print(f"## {name}: {(m.__doc__ or '').strip().splitlines()[0] if m.__doc__ else ''}")
        for n, obj in vars(m).items():
            if n.startswith("_") or getattr(obj, "__module__", "") != m.__name__ or not callable(obj):
                continue
            doc = (inspect.getdoc(obj) or "").splitlines()
            print(f"  {n}{'' if inspect.isclass(obj) else str(inspect.signature(obj))[:90]}  {doc[0] if doc else ''}")
