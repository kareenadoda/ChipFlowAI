"""The language model and the answer format shared by the agent and the baseline."""

import os

from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

DEFAULT_MODEL = "qwen3:8b"


class Diagnosis(BaseModel):
    """A root cause and a one-place fix."""

    root_cause: str = Field(description="What is wrong in the design and why it causes the failure")
    evidence: list[str] = Field(
        description="1 to 3 short lines copied word for word from the log, spec, waveform or code"
    )
    old_code: str = Field(
        description="The faulty code copied exactly from the design, without line numbers. "
        "Must appear only once in the file."
    )
    new_code: str = Field(description="The corrected code that replaces old_code")


def get_model(name: str | None = None) -> ChatOllama:
    # Ollama's default context is small and silently cuts off long prompts, so set it.
    return ChatOllama(
        model=name or os.environ.get("CHIPFLOW_MODEL", DEFAULT_MODEL),
        temperature=0,
        seed=7,
        num_ctx=8192,
        reasoning=False,  # hidden "thinking" text is slow on a laptop; both systems run without it
        num_predict=1024,
    )


def for_attempt(model, attempt: int):
    """Retries sample differently; repeating a prompt at temperature 0 repeats the mistake."""
    if attempt == 1 or not isinstance(model, ChatOllama):
        return model
    return model.model_copy(update={"temperature": 0.6, "seed": 7 + attempt})


def tokens(message) -> int:
    return (getattr(message, "usage_metadata", None) or {}).get("total_tokens", 0)
