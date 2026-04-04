"""
Skills Runner — SEO Agent.

Identical pattern to content-agent/skills_runner.py.
Loads a .md skill file, injects variables, calls OpenRouter, returns response.
"""

import json
import logging
from pathlib import Path
from typing import Any, Optional

from openai import OpenAI

from config.settings import OPENROUTER_API_KEY, LLM_MODEL

logger = logging.getLogger(__name__)

_SKILLS_DIR = Path(__file__).parent / "skills"

_client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

_MAX_TOKENS = 4096


def run_skill(skill_name: str, variables: dict[str, Any]) -> str:
    skill_path = _SKILLS_DIR / f"{skill_name}.md"
    if not skill_path.exists():
        raise FileNotFoundError(f"Skill file not found: {skill_path}")

    prompt_template = skill_path.read_text(encoding="utf-8")
    variable_block  = _build_variable_block(variables)
    full_prompt     = f"{prompt_template}\n\n---\n\n{variable_block}"

    logger.info("Running skill: %s", skill_name)

    completion = _client.chat.completions.create(
        model=LLM_MODEL,
        max_tokens=_MAX_TOKENS,
        messages=[{"role": "user", "content": full_prompt}],
    )
    response = completion.choices[0].message.content.strip()
    logger.info("Skill %s completed (%d chars).", skill_name, len(response))
    return response


def call_llm(prompt: str, system: Optional[str] = None) -> str:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    completion = _client.chat.completions.create(
        model=LLM_MODEL,
        max_tokens=_MAX_TOKENS,
        messages=messages,
    )
    return completion.choices[0].message.content.strip()


def _build_variable_block(variables: dict[str, Any]) -> str:
    lines = []
    for key, value in variables.items():
        if isinstance(value, (list, dict)):
            lines.append(f"{key.upper()}:\n{json.dumps(value, indent=2)}")
        else:
            lines.append(f"{key.upper()}: {value}")
    return "\n".join(lines)
