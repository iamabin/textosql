import json
from typing import Any, TypeVar
from langchain_openai import ChatOpenAI
from pydantic import BaseModel
import re

from app.core.config import get_settings


ModelT = TypeVar("ModelT", bound=BaseModel)


def _chat_model(temperature: float, response_format: dict[str, Any] | None):
    settings = get_settings()

    model = ChatOpenAI(
        model=settings.chat_model,
        base_url=settings.openai_base_url,
        api_key=settings.openai_api_key,
        temperature=temperature,
        timeout=settings.openai_timeout_seconds,
        max_retries=0,
        extra_body={"enable_thinking": False},
    )
    if response_format is not None:
        return model.bind(response_format=response_format)
    return model


async def chat_text(
        prompt: str,
        temperature: float = 0.0,
        response_format: dict[str, Any] | None = None,
)->str:
    response= await _chat_model(temperature, response_format).ainvoke(prompt)
    content = response.content
    return content if isinstance(content, str) else str(content)

# TODO need review to understand
async def chat_text_stream(
        prompt: str,
        temperature: float = 0.0,
        response_format: dict[str, Any] | None = None,
):
    async for chunk in _chat_model(temperature, response_format).astream(prompt):
        content = chunk.content
        if content:
            yield content if isinstance(content, str) else str(content)


def json_schema_format(model_cls: type[BaseModel]) -> dict[str, Any]:
    temp ={"type": "json_schema",
        "json_schema": {
            "name": model_cls.__name__, # grab the name of the model class
            "strict": False,
            "schema": model_cls.model_json_schema(), # convert the model class to a JSON schema
        },}
    return temp

## TODO seems redundant
def parse_model(text:str, model_cls:type[ModelT]) -> ModelT:
    try:
        return model_cls.model_validate(json.loads(text))
    except Exception:
        return model_cls.model_validate(extract_json_object(text))


def strip_markdown_code(text: str) -> str:
    match = re.search(r"```[a-zA-Z0-9_-]*\s*(.*?)```", text, re.DOTALL)
    return match.group(1).strip() if match else text.strip()

## TODO May redundant
def extract_json_object(text: str) -> dict[str, Any]:
    cleaned = strip_markdown_code(text)
    decoder = json.JSONDecoder()
    for index, char in enumerate(cleaned):
        if char != "{":
            continue
        try:
            value, _ = decoder.raw_decode(cleaned[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    raise ValueError("No JSON object found in model response")



