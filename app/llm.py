import json
import os
import time
from pathlib import Path
from typing import TypeVar

from google import genai
from pydantic import BaseModel

from app.logger import log, timed

PROMPT_DIR = Path(__file__).resolve().parent.parent / "prompts"
Answer = TypeVar("Answer", bound=BaseModel)


def load_prompt(name: str) -> str:
    return (PROMPT_DIR / f"{name}.txt").read_text(encoding="utf-8")


@timed
def run_llm(prompt_name: str, inputs: dict[str, str], schema: type[Answer]) -> Answer:
    """Run any prompt in prompts/ and return a checked object of type `schema`."""
    client = genai.Client()
    model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
    instructions = load_prompt(prompt_name)
    log.info("llm_start prompt=%s model=%s %s", prompt_name, model,
             " ".join(f"{k}_chars={len(v)}" for k, v in inputs.items()))
    if os.getenv("COUNT_INPUT_TOKENS") == "1":  # extra API calls
        for name, text in {"instructions": instructions, **inputs}.items():
            tokens = client.models.count_tokens(model=model, contents=text).total_tokens
            log.info("input=%s tokens=%d", name, tokens)

    start = time.perf_counter()
    response = client.models.generate_content(
        model=model,
        contents=json.dumps(inputs),
        config={
            "system_instruction": instructions,
            "response_mime_type": "application/json",
            "response_schema": schema,
        },
    )
    usage = response.usage_metadata
    log.info("llm_done prompt=%s seconds=%.2f prompt_tokens=%s output_tokens=%s thinking_tokens=%s total_tokens=%s",
             prompt_name, time.perf_counter() - start, usage.prompt_token_count,
             usage.candidates_token_count, usage.thoughts_token_count, usage.total_token_count)
    return schema.model_validate_json(response.text)