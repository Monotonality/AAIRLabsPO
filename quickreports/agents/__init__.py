from __future__ import annotations

from quickreports.agents.base import BaseAgent
from quickreports.agents.literature import LiteratureAgent, LiteratureResult
from quickreports.agents.outline import OutlineAgent, outline_queries
from quickreports.agents.plotting import PlottingAgent
from quickreports.agents.refinement import RefinementAgent, RefinementResult
from quickreports.agents.section_writing import SectionWritingAgent

__all__ = [
    "BaseAgent",
    "LiteratureAgent",
    "LiteratureResult",
    "OutlineAgent",
    "PlottingAgent",
    "RefinementAgent",
    "RefinementResult",
    "SectionWritingAgent",
    "outline_queries",
]
