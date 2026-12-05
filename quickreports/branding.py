"""Actriant identity constants and academic matplotlib styling.

Reports attribute work to Actriant Research Lab through text and typography.
The report palette is deliberately grayscale; no brand colour is used in
academic manuscripts.
"""

from __future__ import annotations

INK = "#000000"
MUTED = "#666666"
SURFACE = "#FFFFFF"
BORDER = "#D8D8D8"
SERIES = (INK, MUTED, "#888888", "#BBBBBB")
HIGHLIGHT = INK

FONT_STACK = (
    "Times New Roman",
    "Nimbus Roman",
    "Liberation Serif",
    "DejaVu Serif",
    "serif",
)


def apply_matplotlib_style() -> None:
    """Apply an academic, grayscale chart style to matplotlib's rcParams."""

    try:
        import matplotlib as mpl
    except ImportError:  # pragma: no cover - plotting is optional
        return

    from cycler import cycler

    mpl.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": list(FONT_STACK),
            "mathtext.fontset": "stix",
            "font.size": 10,
            "text.color": INK,
            "axes.titlesize": 11,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "axes.labelcolor": INK,
            "axes.edgecolor": INK,
            "axes.linewidth": 0.6,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.prop_cycle": cycler(color=list(SERIES)),
            "grid.color": BORDER,
            "grid.linewidth": 0.5,
            "grid.linestyle": "-",
            "xtick.color": INK,
            "ytick.color": INK,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "figure.facecolor": "#FFFFFF",
            "axes.facecolor": "#FFFFFF",
            "savefig.facecolor": "#FFFFFF",
            "legend.frameon": False,
            "legend.fontsize": 9,
        }
    )
