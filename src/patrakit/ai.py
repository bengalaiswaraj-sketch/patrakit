"""Natural language to report — uses the caller's own LLM account."""

from __future__ import annotations

import json
import os
from typing import Any


_SYSTEM_PROMPT = """\
You are a report generator. Given a user description, produce a valid patrakit \
JSON report definition. Output ONLY valid JSON, no markdown fences, no explanation.

The JSON must follow this structure:
{
  "schema_version": "1.0",
  "title": "Report Title",
  "subtitle": "Optional subtitle",
  "theme": "modern",
  "blocks": [...]
}

Available block types:
- {"type": "heading", "text": "...", "level": 1}  (level 1-3)
- {"type": "text", "text": "..."}
- {"type": "bullet_list", "items": ["item1", "item2"]}
- {"type": "kpi_row", "items": [{"label": "Revenue", "value": "$4.2M"}]}
- {"type": "table", "columns": [{"key": "col", "label": "Col", "format": "text"}], \
"rows": [{"col": "val"}]}
- {"type": "chart", "chart_type": "bar|line|pie", "title": "...", \
"categories": ["A","B"], "series": [{"name": "S1", "values": [1,2]}]}
- {"type": "break"}

Format strings for table columns: text, integer, number:N, percent:N, currency:USD, \
currency:INR, date.

Available themes: modern, classic, minimal.

Generate realistic synthetic data when the user doesn't provide specific numbers. \
Structure the report professionally with clear sections."""


def report_from_prompt(
    prompt: str,
    *,
    provider: str | None = None,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
    max_retries: int = 1,
) -> dict[str, Any]:
    """Send a natural-language prompt to an LLM and return a patrakit JSON dict.

    The caller supplies their own API key (via parameter or env var).
    Supported providers: "openai", "anthropic", "google".
    If provider is None, it is inferred from available env vars.
    """
    provider = provider or _detect_provider()
    api_key = api_key or _get_api_key(provider)

    response_text = _call_llm(
        provider=provider,
        model=model,
        api_key=api_key,
        base_url=base_url,
        prompt=prompt,
    )

    report_json = _extract_json(response_text)

    from patrakit.errors import ReportValidationError
    try:
        from patrakit.model.report import ReportModel
        from pydantic import ValidationError
        ReportModel.model_validate(report_json)
        return report_json
    except (ValidationError, Exception) as first_err:
        if max_retries <= 0:
            raise ReportValidationError(
                f"LLM produced invalid JSON after retries: {first_err}"
            ) from first_err

        retry_prompt = (
            f"The JSON you produced was invalid. Error: {first_err}\n\n"
            f"Original request: {prompt}\n\n"
            "Fix the JSON and return ONLY valid JSON."
        )
        retry_text = _call_llm(
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
            prompt=retry_prompt,
        )
        retry_json = _extract_json(retry_text)
        try:
            ReportModel.model_validate(retry_json)
            return retry_json
        except (ValidationError, Exception) as retry_err:
            raise ReportValidationError(
                f"LLM produced invalid JSON after retry: {retry_err}"
            ) from retry_err


def _detect_provider() -> str:
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.environ.get("OPENAI_API_KEY"):
        return "openai"
    if os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY"):
        return "google"
    raise RuntimeError(
        "No LLM API key found. Set OPENAI_API_KEY, ANTHROPIC_API_KEY, "
        "or GOOGLE_API_KEY (or pass provider= and api_key= explicitly)."
    )


def _get_api_key(provider: str) -> str:
    env_map = {
        "openai": "OPENAI_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
        "google": ["GOOGLE_API_KEY", "GEMINI_API_KEY"],
    }
    keys = env_map.get(provider, [])
    if isinstance(keys, str):
        keys = [keys]
    for key_name in keys:
        val = os.environ.get(key_name)
        if val:
            return val
    raise RuntimeError(
        f"No API key found for provider '{provider}'. "
        f"Set one of: {', '.join(keys if isinstance(keys, list) else [keys])}"
    )


def _call_llm(
    provider: str,
    model: str | None,
    api_key: str,
    base_url: str | None,
    prompt: str,
) -> str:
    if provider == "openai":
        return _call_openai(model or "gpt-4o-mini", api_key, base_url, prompt)
    elif provider == "anthropic":
        return _call_anthropic(model or "claude-sonnet-4-20250514", api_key, prompt)
    elif provider == "google":
        return _call_google(model or "gemini-2.0-flash", api_key, prompt)
    else:
        return _call_openai(model or "gpt-4o-mini", api_key, base_url, prompt)


def _call_openai(model: str, api_key: str, base_url: str | None, prompt: str) -> str:
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError("pip install openai  — required for provider='openai'")

    kwargs: dict[str, Any] = {"api_key": api_key}
    if base_url:
        kwargs["base_url"] = base_url

    client = OpenAI(**kwargs)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content or ""


def _call_anthropic(model: str, api_key: str, prompt: str) -> str:
    try:
        from anthropic import Anthropic
    except ImportError:
        raise ImportError("pip install anthropic  — required for provider='anthropic'")

    client = Anthropic(api_key=api_key)
    response = client.messages.create(
        model=model,
        max_tokens=4096,
        system=_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


def _call_google(model: str, api_key: str, prompt: str) -> str:
    try:
        import google.generativeai as genai
    except ImportError:
        raise ImportError(
            "pip install google-generativeai  — required for provider='google'"
        )

    genai.configure(api_key=api_key)
    gen_model = genai.GenerativeModel(
        model_name=model,
        system_instruction=_SYSTEM_PROMPT,
    )
    response = gen_model.generate_content(prompt)
    return response.text


def _extract_json(text: str) -> dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        start = 1
        if lines[0].startswith("```json"):
            start = 1
        end = len(lines) - 1
        if lines[-1].strip() == "```":
            end = -1
        text = "\n".join(lines[start:end]).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        import re
        match = re.search(r"\{[\s\S]*\}", text)
        if match:
            return json.loads(match.group())
        raise ValueError(f"Could not extract JSON from LLM response: {text[:200]}...")
