"""Exercise PAR GPT's Luna selection and text rendering without provider calls."""

from unittest.mock import MagicMock

import pytest
from langchain_core.messages import AIMessage
from par_ai_core.llm_config import LlmConfig, LlmProvider

from par_gpt.ai_tools import ai_tools
from par_gpt.cli.config import get_model_for_context
from par_gpt.tool_context import clear_tool_context, set_tool_context


def test_cli_light_uses_luna_but_preserves_explicit_models() -> None:
    assert get_model_for_context(LlmProvider.OPENAI, None, True, False) == ("gpt-6-luna", "light")
    assert get_model_for_context(LlmProvider.OPENAI, "explicit-model", True, False) == ("explicit-model", "specified")


def test_light_tool_returns_response_text_not_raw_blocks(monkeypatch: pytest.MonkeyPatch) -> None:
    chosen: list[str] = []
    fake_chat = MagicMock()
    fake_chat.invoke.return_value = AIMessage(content=[{"type": "text", "text": "Fish joke."}])

    def build_chat(config: LlmConfig) -> MagicMock:
        chosen.append(config.model_name)
        return fake_chat

    def no_env(config: LlmConfig) -> LlmConfig:
        return config

    monkeypatch.setattr(LlmConfig, "build_chat_model", build_chat)
    monkeypatch.setattr(LlmConfig, "set_env", no_env)
    try:
        set_tool_context(llm_config=LlmConfig(provider=LlmProvider.OPENAI, model_name="gpt-5.1"))
        assert ai_tools.ai_joke.invoke({"subject": "fish"}) == "Fish joke."
        assert chosen == ["gpt-6-luna"]
    finally:
        clear_tool_context()
