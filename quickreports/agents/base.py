from __future__ import annotations

import logging
from typing import Any

from quickreports.llm.client import LLMClient


class BaseAgent:
    name = "agent"

    def __init__(self, llm: LLMClient, logger: logging.Logger | None = None):
        self.llm = llm
        self.logger = logger or logging.getLogger(f"quickreports.{self.name}")

    def log(self, message: str, *args: Any, **kwargs: Any) -> None:
        self.logger.info(message, *args, **kwargs)

    def warn(self, message: str, *args: Any, **kwargs: Any) -> None:
        self.logger.warning(message, *args, **kwargs)
