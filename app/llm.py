

import json
import os
import time
from pathlib import Path
from typing import TypeVar

import requests
from google import genai
from pydantic import BaseModel

from app.logger import log, timed

PROMPT_DIR = Path(__file__).resolve().parent.parent / "prompts"
Answer = TypeVar("Answer", bound=BaseModel)


def load_prompt(name: str) -> str:
    return (PROMPT_DIR / f"{name}.txt").read_text(encoding="utf-8")


def call_gemini(instructions: str, inputs: dict, schema: type[BaseModel]):
    model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
    client = genai.Client()
    if os.getenv("COUNT_INPUT_TOKENS") == "1":  # extra API calls
        for name, text in {"instructions": instructions, **inputs}.items():
            tokens = client.models.count_tokens(model=model, contents=text).total_tokens
            log.info("input=%s tokens=%d", name, tokens)
    response = client.models.generate_content(
        model=model,
        contents=json.dumps(inputs),
        config={"system_instruction": instructions,
                "response_mime_type": "application/json",
                "response_schema": schema},
    )
    u = response.usage_metadata
    usage = (f"prompt_tokens={u.prompt_token_count} output_tokens={u.candidates_token_count} "
             f"thinking_tokens={u.thoughts_token_count} total_tokens={u.total_token_count}")
    return response.text, model, usage


def call_chat_api(url: str, model: str, headers: dict, instructions: str,
                  inputs: dict, schema: type[BaseModel]):
    """Shared by providers that accept OpenAI-style chat requests."""
    system = (f"{instructions}\nReply only with JSON matching this schema:\n"
              f"{json.dumps(schema.model_json_schema())}")
    response = requests.post(url, headers=headers, timeout=280, json={
        "model": model,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": json.dumps(inputs)}],
        "response_format": {"type": "json_object"},
    })
    if not response.ok:
        log.error("LLM error %s: %s", response.status_code, response.text[:500])
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"], model, f"usage={data.get('usage')}"


def call_ollama(instructions, inputs, schema):
    return call_chat_api("http://localhost:11434/v1/chat/completions",
                         os.environ["OLLAMA_MODEL"], {}, instructions, inputs, schema)


def call_groq(instructions, inputs, schema):
    return call_chat_api("https://api.groq.com/openai/v1/chat/completions",
                         os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
                         {"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"},
                         instructions, inputs, schema)


def call_fake(instructions, inputs, schema):
    """Sample answers for testing the app. No model is called."""
    plan = {k: ["Sample tip"] for k in ("resume_tips", "project_ideas", "project_stories",
                                        "interview_steps", "networking_tips")}
    question = {"question": "Sample question?", "difficulty": "Easy", "criteria": ["Sample point"]}
    review = {"score": 6, "why": "Sample", "lacked": "Sample", "what_it_asked": "Sample",
              "better_answer": "Sample", "resources": ["Sample topic"]}
    count = int(inputs.get("count", 3))
    items = len(json.loads(inputs.get("items", "[]")))
    samples = {
        "SkillAnalysis": {"demonstrated_skills": ["Python"], "plan": plan, "requirements": [
            {"skill": "AWS", "category": "Tools", "must_have": True,
             "evidenced": False, "evidence": ""}]},
        "Questions": {"questions": [question] * count},
        "Evaluation": {"score": 7, "strength": "Sample", "improvement": "Sample"},
        "InterviewReview": {"summary": "Sample", "highlights": ["One", "Two", "Three"],
                            "reviews": [review] * items},
    }
    return json.dumps(samples[schema.__name__]), "fake", "tokens=0"


# To add a provider: write a call_... function and list it here
PROVIDERS = {"gemini": call_gemini, "ollama": call_ollama, "groq": call_groq,
             "fake": call_fake}


@timed
def run_llm(prompt_name: str, inputs: dict[str, str], schema: type[Answer]) -> Answer:
    """Run any prompt in prompts/ with the provider chosen by LLM_USE."""
    provider = os.getenv("LLM_USE", "gemini").strip().lower()
    if provider not in PROVIDERS:
        raise ValueError(f"LLM_USE must be one of: {', '.join(PROVIDERS)}")
    log.info("llm_start prompt=%s provider=%s %s", prompt_name, provider,
             " ".join(f"{k}_chars={len(v)}" for k, v in inputs.items()))
    start = time.perf_counter()
    text, model, usage = PROVIDERS[provider](load_prompt(prompt_name), inputs, schema)
    log.info("llm_done prompt=%s model=%s seconds=%.2f %s",
             prompt_name, model, time.perf_counter() - start, usage)
    return schema.model_validate_json(text)






# import json
# import os
# import time
# from pathlib import Path
# from typing import TypeVar

# import requests
# from google import genai
# from pydantic import BaseModel

# from app.logger import log, timed

# PROMPT_DIR = Path(__file__).resolve().parent.parent / "prompts"
# Answer = TypeVar("Answer", bound=BaseModel)


# def load_prompt(name: str) -> str:
#     return (PROMPT_DIR / f"{name}.txt").read_text(encoding="utf-8")


# def call_gemini(instructions: str, inputs: dict, schema: type[BaseModel]):
#     model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
#     client = genai.Client()
#     if os.getenv("COUNT_INPUT_TOKENS") == "1":  # extra API calls
#         for name, text in {"instructions": instructions, **inputs}.items():
#             tokens = client.models.count_tokens(model=model, contents=text).total_tokens
#             log.info("input=%s tokens=%d", name, tokens)
#     response = client.models.generate_content(
#         model=model,
#         contents=json.dumps(inputs),
#         config={"system_instruction": instructions,
#                 "response_mime_type": "application/json",
#                 "response_schema": schema},
#     )
#     u = response.usage_metadata
#     usage = (f"prompt_tokens={u.prompt_token_count} output_tokens={u.candidates_token_count} "
#              f"thinking_tokens={u.thoughts_token_count} total_tokens={u.total_token_count}")
#     return response.text, model, usage


# def call_chat_api(url: str, model: str, headers: dict, instructions: str,
#                   inputs: dict, schema: type[BaseModel]):
#     """Shared by providers that accept OpenAI-style chat requests."""
#     system = (f"{instructions}\nReply only with JSON matching this schema:\n"
#               f"{json.dumps(schema.model_json_schema())}")
#     response = requests.post(url, headers=headers, timeout=280, json={
#         "model": model,
#         "messages": [{"role": "system", "content": system},
#                      {"role": "user", "content": json.dumps(inputs)}],
#         "response_format": {"type": "json_object"},
#     })
#     if not response.ok:
#         log.error("LLM error %s: %s", response.status_code, response.text[:500])
#     response.raise_for_status()
#     data = response.json()
#     return data["choices"][0]["message"]["content"], model, f"usage={data.get('usage')}"


# def call_ollama(instructions, inputs, schema):
#     return call_chat_api("http://localhost:11434/v1/chat/completions",
#                          os.environ["OLLAMA_MODEL"], {}, instructions, inputs, schema)


# def call_groq(instructions, inputs, schema):
#     return call_chat_api("https://api.groq.com/openai/v1/chat/completions",
#                          os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
#                          {"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"},
#                          instructions, inputs, schema)


# # To add a provider: write a call_... function and list it here
# PROVIDERS = {"gemini": call_gemini, "ollama": call_ollama, "groq": call_groq}


# @timed
# def run_llm(prompt_name: str, inputs: dict[str, str], schema: type[Answer]) -> Answer:
#     """Run any prompt in prompts/ with the provider chosen by LLM_USE."""
#     provider = os.getenv("LLM_USE", "gemini").strip().lower()
#     if provider not in PROVIDERS:
#         raise ValueError(f"LLM_USE must be one of: {', '.join(PROVIDERS)}")
#     log.info("llm_start prompt=%s provider=%s %s", prompt_name, provider,
#              " ".join(f"{k}_chars={len(v)}" for k, v in inputs.items()))
#     start = time.perf_counter()
#     text, model, usage = PROVIDERS[provider](load_prompt(prompt_name), inputs, schema)
#     log.info("llm_done prompt=%s model=%s seconds=%.2f %s",
#              prompt_name, model, time.perf_counter() - start, usage)
#     return schema.model_validate_json(text)








# # VERSION 1:

# # import json
# # import os
# # import time
# # from pathlib import Path
# # from typing import TypeVar

# # from google import genai
# # from pydantic import BaseModel

# # from app.logger import log, timed

# # PROMPT_DIR = Path(__file__).resolve().parent.parent / "prompts"
# # Answer = TypeVar("Answer", bound=BaseModel)


# # def load_prompt(name: str) -> str:
# #     return (PROMPT_DIR / f"{name}.txt").read_text(encoding="utf-8")


# # @timed
# # def run_llm(prompt_name: str, inputs: dict[str, str], schema: type[Answer]) -> Answer:
# #     """Run any prompt in prompts/ and return a checked object of type `schema`."""
# #     client = genai.Client()
# #     model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
# #     instructions = load_prompt(prompt_name)
# #     log.info("llm_start prompt=%s model=%s %s", prompt_name, model,
# #              " ".join(f"{k}_chars={len(v)}" for k, v in inputs.items()))
# #     if os.getenv("COUNT_INPUT_TOKENS") == "1":  # extra API calls
# #         for name, text in {"instructions": instructions, **inputs}.items():
# #             tokens = client.models.count_tokens(model=model, contents=text).total_tokens
# #             log.info("input=%s tokens=%d", name, tokens)

# #     start = time.perf_counter()
# #     response = client.models.generate_content(
# #         model=model,
# #         contents=json.dumps(inputs),
# #         config={
# #             "system_instruction": instructions,
# #             "response_mime_type": "application/json",
# #             "response_schema": schema,
# #         },
# #     )
# #     usage = response.usage_metadata
# #     log.info("llm_done prompt=%s seconds=%.2f prompt_tokens=%s output_tokens=%s thinking_tokens=%s total_tokens=%s",
# #              prompt_name, time.perf_counter() - start, usage.prompt_token_count,
# #              usage.candidates_token_count, usage.thoughts_token_count, usage.total_token_count)
# #     return schema.model_validate_json(response.text)