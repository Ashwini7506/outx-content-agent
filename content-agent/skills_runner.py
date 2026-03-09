"""
Skills Runner.

Loads a .md skill file, injects variables, calls the LLM via OpenRouter, and returns the response.
This is the single execution layer for all agent skill calls.

Usage:
    result = run_skill("write_linkedin_post", {
        "TOPIC": "Why cold outreach fails",
        "KEYWORD": "LinkedIn intent signals",
        "PERSONA": "hunter",
        "WEEK_NUMBER": "27",
        "PLAYBOOK_NAME": "[PLAYBOOK_NAME]",
        "COMMENT_KEYWORD": "[COMMENT_KEYWORD]",
    })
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

# Token budget per skill call
_MAX_TOKENS = 4096


def run_skill(skill_name: str, variables: dict[str, Any]) -> str:
    """
    Load a skill .md file, inject variables, and call the LLM.

    skill_name: filename without extension (e.g. "write_linkedin_post")
    variables : dict of UPPER_CASE keys -> values to inject into the prompt

    Returns the LLM response text as a string.
    """
    skill_path = _SKILLS_DIR / f"{skill_name}.md"
    if not skill_path.exists():
        raise FileNotFoundError(f"Skill file not found: {skill_path}")

    prompt_template = skill_path.read_text(encoding="utf-8")

    # Build the user turn: append variable values after the skill instructions
    variable_block = _build_variable_block(variables)
    full_prompt = f"{prompt_template}\n\n---\n\n{variable_block}"

    logger.info("Running skill: %s (vars: %s)", skill_name, list(variables.keys()))

    try:
        completion = _client.chat.completions.create(
            model=LLM_MODEL,
            max_tokens=_MAX_TOKENS,
            messages=[
                {"role": "user", "content": full_prompt}
            ],
        )
        response = completion.choices[0].message.content.strip()
        logger.info("Skill %s completed (%d chars).", skill_name, len(response))
        return response

    except Exception as exc:
        logger.error("LLM API error in skill %s: %s", skill_name, exc)
        raise RuntimeError(f"Skill '{skill_name}' failed: {exc}") from exc


def run_skill_with_system(skill_name: str, variables: dict[str, Any], system_prompt: str) -> str:
    """
    Same as run_skill but with an explicit system prompt.
    """
    skill_path = _SKILLS_DIR / f"{skill_name}.md"
    if not skill_path.exists():
        raise FileNotFoundError(f"Skill file not found: {skill_path}")

    prompt_template = skill_path.read_text(encoding="utf-8")
    variable_block  = _build_variable_block(variables)
    user_content    = f"{prompt_template}\n\n---\n\n{variable_block}"

    try:
        completion = _client.chat.completions.create(
            model=LLM_MODEL,
            max_tokens=_MAX_TOKENS,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
        )
        return completion.choices[0].message.content.strip()
    except Exception as exc:
        raise RuntimeError(f"Skill '{skill_name}' failed: {exc}") from exc


def call_llm(prompt: str, system: Optional[str] = None, max_tokens: int = _MAX_TOKENS) -> str:
    """
    Direct LLM call for agent orchestration logic that doesn't map to a skill file.
    """
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    try:
        completion = _client.chat.completions.create(
            model=LLM_MODEL,
            max_tokens=max_tokens,
            messages=messages,
        )
        return completion.choices[0].message.content.strip()
    except Exception as exc:
        raise RuntimeError(f"LLM API call failed: {exc}") from exc


# ── Internal ───────────────────────────────────────────────────────────────────

def _build_variable_block(variables: dict[str, Any]) -> str:
    """
    Render variables as a labelled block appended to the prompt.
    """
    lines = []
    for key, value in variables.items():
        if isinstance(value, (list, dict)):
            lines.append(f"{key.upper()}:\n{json.dumps(value, indent=2)}")
        else:
            lines.append(f"{key.upper()}: {value}")
    return "\n".join(lines)
