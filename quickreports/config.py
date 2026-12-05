from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_WRITER_MODEL = "gemini-3.1-pro-preview"
DEFAULT_REFLECTION_MODEL = "gemini-3.1-pro-preview"
DEFAULT_PLOTTING_MODEL = "gemini-3.1-pro-preview"
DEFAULT_IMAGE_MODEL = "gemini-3-pro-image-preview"


def load_dotenv_if_available(dotenv_path: Path | str | None = None) -> None:
    """Load a .env file when python-dotenv is installed.

    The import is intentionally lazy so that ``--help`` and dry runs work in a
    bare environment.
    """

    try:
        from dotenv import load_dotenv
    except Exception:
        return

    load_dotenv(dotenv_path=dotenv_path, override=False)


@dataclass
class Settings:
    writer_model: str = DEFAULT_WRITER_MODEL
    reflection_model: str = DEFAULT_REFLECTION_MODEL
    plotting_model: str = DEFAULT_PLOTTING_MODEL
    image_model: str = DEFAULT_IMAGE_MODEL
    gemini_api_key: str | None = None
    vertex_project: str | None = None
    vertex_location: str | None = None
    openai_api_key: str | None = None
    openai_base_url: str | None = None
    semantic_scholar_api_key: str | None = None

    @classmethod
    def from_env(cls, dotenv_path: Path | str | None = None) -> "Settings":
        load_dotenv_if_available(dotenv_path)
        return cls(
            writer_model=os.getenv("QUICKREPORTS_WRITER_MODEL", DEFAULT_WRITER_MODEL),
            reflection_model=os.getenv(
                "QUICKREPORTS_REFLECTION_MODEL", DEFAULT_REFLECTION_MODEL
            ),
            plotting_model=os.getenv(
                "QUICKREPORTS_PLOTTING_MODEL", DEFAULT_PLOTTING_MODEL
            ),
            image_model=os.getenv("QUICKREPORTS_IMAGE_MODEL", DEFAULT_IMAGE_MODEL),
            gemini_api_key=os.getenv("GEMINI_API_KEY") or None,
            vertex_project=os.getenv("VERTEX_AI_PROJECT") or None,
            vertex_location=os.getenv("VERTEX_AI_LOCATION") or None,
            openai_api_key=os.getenv("OPENAI_API_KEY") or None,
            openai_base_url=os.getenv("OPENAI_BASE_URL") or None,
            semantic_scholar_api_key=os.getenv("SEMANTIC_SCHOLAR_API_KEY") or None,
        )

    def has_gemini_credentials(self) -> bool:
        return bool(
            self.gemini_api_key
            or (self.vertex_project and self.vertex_location)
        )
