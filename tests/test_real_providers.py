"""The real API adapters, exercised against a fake SDK.

These adapters were the one part of the system with no test behind them, and
they are the part that only ever runs when money is being spent. That is the
worst place for a gap: a mistake here is not caught by CI, it is caught by a
paid sweep failing on its first call, or - far worse - by a sweep that
completes and reports token counts that were never what the API charged for.

Nothing here contacts an API. A fake stands in for the SDK client, so what is
under test is exactly the adapter: the call it builds, the text it joins back
together, and the usage it reports.
"""

from __future__ import annotations

import sys
import types

import pytest

from mawe.bench.experiment import MODEL_PRICING, pricing_for
from mawe.llm.base import LLMProvider, ProviderError


# --------------------------------------------------------------- the fake
class FakeBlock:
    def __init__(self, text, type="text"):
        self.text = text
        self.type = type


class FakeUsage:
    def __init__(self, input_tokens, output_tokens):
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens


class FakeMessage:
    def __init__(self, blocks, usage, stop_reason="end_turn"):
        self.content = blocks
        self.usage = usage
        self.stop_reason = stop_reason


class FakeMessages:
    def __init__(self, owner):
        self._owner = owner

    def create(self, **kwargs):
        # The real SDK rejects unknown keyword arguments, which is the whole
        # reason this test exists: `temperature` was removed from the Messages
        # API and passing it raises TypeError before a request is ever made.
        allowed = {"model", "max_tokens", "system", "messages", "stream",
                   "stop_sequences", "tools", "tool_choice", "thinking",
                   "output_config", "metadata", "service_tier"}
        unexpected = set(kwargs) - allowed
        if unexpected:
            raise TypeError(
                f"Messages.create() got an unexpected keyword argument "
                f"{sorted(unexpected)[0]!r}")
        self._owner.calls.append(kwargs)
        return self._owner.reply


class FakeAnthropic:
    """Records how it was constructed and what it was asked for."""

    instances = []

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.calls = []
        self.reply = FakeMessage(
            [FakeBlock('{"verdict": "approve"}')], FakeUsage(120, 34))
        self.messages = FakeMessages(self)
        FakeAnthropic.instances.append(self)


@pytest.fixture
def fake_sdk(monkeypatch):
    """Install a fake `anthropic` module for the duration of one test."""
    FakeAnthropic.instances = []
    module = types.ModuleType("anthropic")
    module.Anthropic = FakeAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", module)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-not-a-real-key")
    # the adapter is imported at call time, so drop any cached copy
    monkeypatch.delitem(sys.modules, "mawe.llm.anthropic_provider",
                        raising=False)
    return FakeAnthropic


# --------------------------------------------------------------- the tests
def test_missing_key_is_a_clear_error(fake_sdk, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from mawe.llm.anthropic_provider import AnthropicProvider

    with pytest.raises(ProviderError) as caught:
        AnthropicProvider()
    assert "ANTHROPIC_API_KEY" in str(caught.value)


def test_satisfies_the_provider_protocol(fake_sdk):
    from mawe.llm.anthropic_provider import AnthropicProvider

    assert isinstance(AnthropicProvider(), LLMProvider)


def test_retries_are_raised_for_a_long_sweep(fake_sdk):
    from mawe.llm.anthropic_provider import AnthropicProvider

    AnthropicProvider()
    built = fake_sdk.instances[-1].kwargs
    # The SDK default is 2. A sweep is hundreds of calls, and one 429 at the
    # default would end it partway with everything before it already paid for.
    assert built["max_retries"] >= 8
    assert built["timeout"] >= 300


def test_temperature_is_accepted_and_not_forwarded(fake_sdk):
    """The regression this file was written for.

    The Messages API dropped `temperature` in SDK 2.x. Every agent passes one,
    so forwarding it raises TypeError on the first call of a paid run - after
    the key is validated and before anything useful happens.
    """
    from mawe.llm.anthropic_provider import AnthropicProvider

    provider = AnthropicProvider()
    response = provider.complete("system", "user", temperature=0.2)

    sent = fake_sdk.instances[-1].calls[-1]
    assert "temperature" not in sent
    assert response.meta["temperature_applied"] is False
    assert provider.applies_temperature is False


def test_reports_the_usage_the_api_returned(fake_sdk):
    from mawe.llm.anthropic_provider import AnthropicProvider

    response = AnthropicProvider().complete("system", "user")
    # Not estimated from the text: these are the numbers the bill is based on.
    assert response.prompt_tokens == 120
    assert response.completion_tokens == 34
    assert response.total_tokens == 154


def test_joins_text_blocks_and_ignores_the_others(fake_sdk):
    from mawe.llm.anthropic_provider import AnthropicProvider

    provider = AnthropicProvider()
    client = fake_sdk.instances[-1]
    client.reply = FakeMessage(
        [FakeBlock("part one "), FakeBlock("ignored", type="thinking"),
         FakeBlock("part two")], FakeUsage(1, 1))

    assert provider.complete("s", "u").text == "part one part two"


def test_output_ceiling_leaves_room_for_a_whole_file(fake_sdk):
    """The Developer agent returns entire source files inside a JSON string.

    A truncated response costs the same as a complete one and scores zero, so
    the ceiling has to be above what any benchmark task needs.
    """
    from mawe.llm.anthropic_provider import AnthropicProvider

    provider = AnthropicProvider()
    provider.complete("s", "u")
    assert fake_sdk.instances[-1].calls[-1]["max_tokens"] >= 8192

    provider.complete("s", "u", max_tokens=256)
    assert fake_sdk.instances[-1].calls[-1]["max_tokens"] == 256


def test_sends_the_configured_model(fake_sdk):
    from mawe.llm.anthropic_provider import AnthropicProvider

    AnthropicProvider(model="claude-haiku-5-5").complete("s", "u")
    assert fake_sdk.instances[-1].calls[-1]["model"] == "claude-haiku-5-5"


def test_mock_model_name_falls_back_to_the_default(fake_sdk):
    """`MAWE_MODEL=mock-1` is the committed default, so a user who sets only
    MAWE_PROVIDER=anthropic must not send "mock-1" to the API."""
    from mawe.llm.anthropic_provider import DEFAULT_MODEL, AnthropicProvider

    assert AnthropicProvider(model="mock-1").model == DEFAULT_MODEL


# ------------------------------------------------------------- the pricing
def test_the_default_model_has_a_known_rate():
    from mawe.llm.anthropic_provider import DEFAULT_MODEL

    assert DEFAULT_MODEL in MODEL_PRICING, (
        f"{DEFAULT_MODEL} is the model a paid sweep will run, so its rate has "
        f"to be in the table or every cost in the report is a guess")


def test_pricing_follows_the_model_not_the_provider():
    cheap = pricing_for("anthropic", "claude-haiku-5-5")
    dear = pricing_for("anthropic", "claude-opus-5-5")
    assert cheap.completion_per_mtok < dear.completion_per_mtok


def test_fixtures_are_free():
    for name in ("mock", "oracle"):
        assert pricing_for(name, "anything").cost(1_000_000, 1_000_000) == 0.0


def test_an_unknown_model_is_priced_high_and_says_so():
    """Never $0.00: a model missing from the table should make a cost estimate
    too high, which is noticed, rather than too low, which is not."""
    unknown = pricing_for("anthropic", "claude-something-unreleased")
    assert unknown.cost(1_000_000, 1_000_000) > 0
    assert "unknown" in unknown.label.lower()
    assert unknown.completion_per_mtok >= max(
        p.completion_per_mtok for p in MODEL_PRICING.values())
