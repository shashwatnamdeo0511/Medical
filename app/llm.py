import json
from typing import Type, TypeVar

from openai import OpenAI
from pydantic import BaseModel, ValidationError

from app.config import settings

T = TypeVar("T", bound=BaseModel)

# Groq's free tier caps tokens per minute and the five specialists run in parallel, so
# 429s are expected. The SDK waits (honoring Retry-After) and retries on 429/5xx.
_client = OpenAI(api_key=settings.groq_api_key, base_url=settings.groq_base_url, max_retries=8)


def call_llm_structured(
    system_prompt: str,
    user_prompt: str,
    schema: Type[T],
    max_retries: int = 2,
    image_data_url: str | None = None,
) -> T:
    """Calls the Groq chat completion API in JSON mode and validates the result
    against `schema`, retrying with error feedback on parse/validation failure.

    Groq's JSON mode guarantees syntactically valid JSON but not schema
    conformance, so the target schema is also embedded in the prompt and
    pydantic validation errors are fed back to the model on retry.

    When `image_data_url` is set (a `data:image/...;base64,...` URL), the user
    message is sent as multi-part vision content and routed to
    `settings.groq_vision_model` instead of the text-only model.
    """
    schema_hint = (
        f"Respond with ONLY a JSON object matching this schema (no prose, no markdown fences): "
        f"{json.dumps(schema.model_json_schema())}"
    )
    user_text = f"{user_prompt}\n\n{schema_hint}"
    user_content = (
        [
            {"type": "text", "text": user_text},
            {"type": "image_url", "image_url": {"url": image_data_url}},
        ]
        if image_data_url
        else user_text
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]
    model = settings.groq_vision_model if image_data_url else settings.groq_model

    last_error: Exception = ValueError("no attempts made")
    for _ in range(max_retries + 1):
        response = _client.chat.completions.create(
            model=model,
            messages=messages,
            response_format={"type": "json_object"},
            # Groq's default budget is 1024 and includes reasoning tokens. JSON mode
            # also requires reasoning to be kept out of the message content.
            reasoning_effort="low",
            max_completion_tokens=4096,
            extra_body={"reasoning_format": "hidden"},
        )
        raw = response.choices[0].message.content or ""
        try:
            return schema.model_validate_json(raw)
        except (ValidationError, json.JSONDecodeError) as exc:
            last_error = exc
            messages.append({"role": "assistant", "content": raw})
            messages.append(
                {
                    "role": "user",
                    "content": f"Your previous output was invalid: {exc}. Return ONLY valid JSON matching the schema.",
                }
            )

    raise last_error
