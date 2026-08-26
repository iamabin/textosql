from functools import lru_cache

from pathlib import Path



PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompts"


@lru_cache

def load_prompt(name: str) -> str:
    path = PROMPT_DIR / name

    if not path.exists():
        raise FileNotFoundError(f"Prompt {name} not found")

    return path.read_text(encoding="utf-8")
def render_prompt(name: str, variables: dict[str, object]) -> str:
    prompt = load_prompt(name)
    for key, value in variables.items():
        prompt = prompt.replace("{" + key + "}", str(value))
    return prompt