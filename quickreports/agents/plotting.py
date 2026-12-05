from __future__ import annotations

import logging
import shutil
from pathlib import Path
from typing import Any

from quickreports.agents.base import BaseAgent
from quickreports.branding import BRAND_ORANGE, INK, MUTED, apply_matplotlib_style
from quickreports.llm.client import LLMClient
from quickreports.utils.files import (
    ensure_dir,
    read_json,
    slugify,
    write_json,
)

FIGURE_SUFFIXES = {".pdf", ".png", ".jpg", ".jpeg", ".svg"}


class PlottingAgent(BaseAgent):
    name = "plotting"

    def __init__(self, llm: LLMClient, logger: logging.Logger | None = None):
        super().__init__(llm, logger)

    def run(
        self,
        *,
        raw_materials_dir: Path,
        latex_writeup_dir: Path,
        model: str | None = None,
        render_plots: bool = True,
    ) -> list[dict[str, Any]]:
        source_dir = raw_materials_dir / "figures"
        target_dir = ensure_dir(latex_writeup_dir / "figures")
        figures: list[dict[str, Any]] = []

        if source_dir.exists():
            for item in sorted(source_dir.iterdir()):
                if item.is_file() and item.suffix.lower() in FIGURE_SUFFIXES:
                    destination = target_dir / item.name
                    shutil.copy2(item, destination)
                    figures.append(_provided_figure_entry(item.name))

        specs = read_json(raw_materials_dir / "plots.json", default=[])
        if render_plots and isinstance(specs, list):
            for spec in specs:
                if not isinstance(spec, dict):
                    continue
                try:
                    figure = self._render_plot(spec, target_dir)
                except Exception as exc:  # noqa: BLE001 - plotting is best effort
                    self.warn("Could not render plot %r: %s", spec.get("title"), exc)
                    continue
                if figure:
                    figures.append(figure)

        if not figures:
            self.warn(
                "No figures supplied and no plots rendered. Compilation may fail "
                "if the manuscript references figures."
            )

        write_json(target_dir / "info.json", figures)
        self.log("Prepared %d figure(s)", len(figures))
        return figures

    def _render_plot(self, spec: dict[str, Any], target_dir: Path) -> dict[str, Any]:
        try:
            import matplotlib

            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
        except ImportError as exc:  # pragma: no cover - depends on environment
            raise RuntimeError(
                "matplotlib is required to render plots: pip install matplotlib"
            ) from exc

        apply_matplotlib_style()

        title = str(spec.get("title") or spec.get("name") or "Figure")
        kind = str(spec.get("kind") or "bar").lower()
        filename = str(spec.get("file") or f"{slugify(title)}.png")
        if Path(filename).suffix.lower() not in {".png", ".pdf", ".jpg", ".jpeg"}:
            filename += ".png"

        x_values = spec.get("x") or []
        y_values = spec.get("y") or []
        if not y_values:
            raise ValueError("plot spec needs a non-empty 'y' array")

        fig, ax = plt.subplots(figsize=tuple(spec.get("figsize") or (7, 4)))
        xs = x_values if len(x_values) == len(y_values) else list(range(len(y_values)))

        if kind == "line":
            ax.plot(
                xs,
                y_values,
                color=INK,
                linewidth=1.8,
                marker="o",
                markersize=4,
                markerfacecolor=BRAND_ORANGE,
                markeredgecolor=INK,
            )
        else:
            bars = ax.bar([str(value) for value in xs], y_values, color=INK, width=0.62)
            highlight = _highlight_index(spec.get("highlight"), xs, y_values)
            bars[highlight].set_color(BRAND_ORANGE)
            ax.bar_label(
                bars,
                labels=[_format_value(value) for value in y_values],
                padding=2,
                color=MUTED,
                fontsize=9,
            )

        ax.set_title(title, loc="left", pad=12)
        ax.set_axisbelow(True)
        if spec.get("xlabel"):
            ax.set_xlabel(str(spec["xlabel"]))
        if spec.get("ylabel"):
            ax.set_ylabel(str(spec["ylabel"]))
        fig.tight_layout()

        output_path = target_dir / filename
        fig.savefig(output_path, dpi=int(spec.get("dpi") or 200))
        plt.close(fig)

        return {
            "file": filename,
            "caption": str(spec.get("caption") or title),
            "label": str(spec.get("label") or f"fig:{slugify(title)}"),
        }


def _format_value(value: Any) -> str:
    if isinstance(value, float):
        return f"{value:.3g}"
    return str(value)


def _highlight_index(highlight: Any, xs: list[Any], y_values: list[Any]) -> int:
    if isinstance(highlight, int) and 0 <= highlight < len(y_values):
        return highlight
    if isinstance(highlight, str):
        for index, label in enumerate(xs):
            if str(label) == highlight:
                return index
    return len(y_values) - 1


def _provided_figure_entry(filename: str) -> dict[str, Any]:
    stem = Path(filename).stem.replace("_", " ").replace("-", " ").strip()
    title = stem.title() if stem else filename
    return {
        "file": filename,
        "caption": title,
        "label": f"fig:{slugify(stem or filename)}",
    }
