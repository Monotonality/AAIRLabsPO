from __future__ import annotations

import json
import re
from typing import Any

from quickreports.config import Settings


class LLMError(RuntimeError):
    pass


def is_openai_model(model: str) -> bool:
    name = model.lower()
    return name.startswith(("gpt", "o1", "o3", "o4")) or "gpt" in name


def _is_reasoning_model(model: str) -> bool:
    name = model.lower()
    return name.startswith(("o1", "o3", "o4"))


def extract_json(text: str) -> Any:
    """Parse JSON from a model response, tolerating code fences and chatter."""

    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    for opener, closer in (("{", "}"), ("[", "]")):
        start = cleaned.find(opener)
        end = cleaned.rfind(closer)
        if start != -1 and end > start:
            try:
                return json.loads(cleaned[start : end + 1])
            except json.JSONDecodeError:
                continue

    raise LLMError("Model response did not contain valid JSON")


class LLMClient:
    """Thin unified wrapper over Gemini and OpenAI chat models."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self._gemini_client = None
        self._openai_client = None

    def _get_gemini_client(self):
        if self._gemini_client is not None:
            return self._gemini_client

        try:
            from google import genai
        except ImportError as exc:  # pragma: no cover - depends on environment
            raise LLMError(
                "google-genai is required for Gemini models: pip install google-genai"
            ) from exc

        kwargs: dict[str, Any] = {}
        if self.settings.gemini_api_key:
            kwargs["api_key"] = self.settings.gemini_api_key
        elif self.settings.vertex_project and self.settings.vertex_location:
            kwargs["vertexai"] = True
            kwargs["project"] = self.settings.vertex_project
            kwargs["location"] = self.settings.vertex_location
        else:
            raise LLMError(
                "No Gemini credentials. Set GEMINI_API_KEY or "
                "VERTEX_AI_PROJECT + VERTEX_AI_LOCATION."
            )

        self._gemini_client = genai.Client(**kwargs)
        return self._gemini_client

    def _get_openai_client(self):
        if self._openai_client is not None:
            return self._openai_client

        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover - depends on environment
            raise LLMError(
                "openai is required for OpenAI models: pip install openai"
            ) from exc

        if not self.settings.openai_api_key:
            raise LLMError("No OpenAI credentials. Set OPENAI_API_KEY.")

        kwargs: dict[str, Any] = {"api_key": self.settings.openai_api_key}
        if self.settings.openai_base_url:
            kwargs["base_url"] = self.settings.openai_base_url
        self._openai_client = OpenAI(**kwargs)
        return self._openai_client

    def generate(
        self,
        prompt: str,
        *,
        model: str,
        system_instruction: str | None = None,
        temperature: float = 0.7,
        json_output: bool = False,
    ) -> str:
        if is_openai_model(model):
            return self._generate_openai(
                prompt,
                model=model,
                system_instruction=system_instruction,
                temperature=temperature,
                json_output=json_output,
            )
        return self._generate_gemini(
            prompt,
            model=model,
            system_instruction=system_instruction,
            temperature=temperature,
            json_output=json_output,
        )

    def generate_json(
        self,
        prompt: str,
        *,
        model: str,
        system_instruction: str | None = None,
        temperature: float = 0.7,
    ) -> Any:
        text = self.generate(
            prompt,
            model=model,
            system_instruction=system_instruction,
            temperature=temperature,
            json_output=True,
        )
        return extract_json(text)

    def _generate_gemini(
        self,
        prompt: str,
        *,
        model: str,
        system_instruction: str | None,
        temperature: float,
        json_output: bool,
    ) -> str:
        from google.genai import types

        config: dict[str, Any] = {"temperature": temperature}
        if system_instruction:
            config["system_instruction"] = system_instruction
        if json_output:
            config["response_mime_type"] = "application/json"

        response = self._get_gemini_client().models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(**config),
        )
        text = getattr(response, "text", None)
        if not text:
            raise LLMError("Gemini returned an empty response")
        return text

    def _generate_openai(
        self,
        prompt: str,
        *,
        model: str,
        system_instruction: str | None,
        temperature: float,
        json_output: bool,
    ) -> str:
        messages: list[dict[str, str]] = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        kwargs: dict[str, Any] = {"model": model, "messages": messages}
        if not _is_reasoning_model(model):
            kwargs["temperature"] = temperature
        if json_output:
            kwargs["response_format"] = {"type": "json_object"}

        response = self._get_openai_client().chat.completions.create(**kwargs)
        content = response.choices[0].message.content
        if not content:
            raise LLMError("OpenAI returned an empty response")
        return content
