"""Actriant brand constants and matplotlib styling.

Values mirror the Actriant Brand Protocol v1.0:
https://github.com/Monotonality/Actriant (BRAND_PROTOCOL.md)
"""

from __future__ import annotations

BRAND_ORANGE = "#E8873A"
INK = "#000000"
MUTED = "#666666"
SURFACE = "#F8F8F8"
BORDER = "#D8D8D8"
SERIES = (INK, MUTED, "#999999", "#CCCCCC")
HIGHLIGHT = BRAND_ORANGE

FONT_STACK = (
    "Jost",
    "Plus Jakarta Sans",
    "Segoe UI",
    "Helvetica Neue",
    "Arial",
    "sans-serif",
)


def apply_matplotlib_style() -> None:
    """Apply the Actriant chart style to matplotlib's global rcParams."""

    try:
        import matplotlib as mpl
    except ImportError:  # pragma: no cover - plotting is optional
        return

    from cycler import cycler

    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": list(FONT_STACK),
            "font.size": 10,
            "text.color": INK,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "axes.labelcolor": INK,
            "axes.edgecolor": BORDER,
            "axes.linewidth": 0.8,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.prop_cycle": cycler(color=list(SERIES)),
            "grid.color": BORDER,
            "grid.linewidth": 0.8,
            "grid.linestyle": "-",
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "figure.facecolor": "#FFFFFF",
            "axes.facecolor": "#FFFFFF",
            "savefig.facecolor": "#FFFFFF",
            "legend.frameon": False,
            "legend.fontsize": 9,
        }
    )
