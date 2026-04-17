"""Live-model benchmark for the benchmark-local brain and agent copies."""

from __future__ import annotations

import pytest

from backend import Model as production_model
from tests.llm_benchmark_agent_copy import BenchmarkFridayAgentCopy
from tests.llm_benchmark_brain_copy import BenchmarkBrainCopy
from tests.llm_benchmark_cases import BENCHMARK_CASES
from tests.llm_benchmark_support import (
    BenchmarkLLMConfig,
    BenchmarkLLMClient,
    BenchmarkLLMUnavailable,
    build_model_summary,
    build_skip_summary,
    evaluate_case,
    get_benchmark_models,
    summarize_failures,
)

PRODUCTION_BRAIN_MODEL = "qwen2.5-1.5b-instruct"


class ProductionBrainAdapter:
    """Run the benchmark against the real production backend.Model classifier."""

    def __init__(self, config: BenchmarkLLMConfig):
        self.config = config
        self._probe_client = BenchmarkLLMClient(config)
        self._original_config = dict(production_model.CONFIG)
        self._original_client = production_model.client
        production_model.CONFIG["model_name"] = config.model_name
        production_model.CONFIG["endpoint"] = config.endpoint
        production_model.CONFIG["api_key"] = config.api_key
        production_model.CONFIG["request_timeout"] = config.timeout
        production_model.client = production_model.OpenAI(
            base_url=config.endpoint,
            api_key=config.api_key,
            timeout=config.timeout,
        )

    def ping(self) -> tuple[str, ...]:
        self._probe_client.complete(
            [
                {"role": "system", "content": "Reply with ok."},
                {"role": "user", "content": "ping"},
            ],
            temperature=0.0,
            max_tokens=4,
        )
        return tuple(self.classify_query("how are you"))

    def classify_query(self, prompt: str) -> list[str]:
        return production_model.classify_query(prompt)

    def close(self) -> None:
        production_model.CONFIG.clear()
        production_model.CONFIG.update(self._original_config)
        production_model.client = self._original_client


def build_brain(config: BenchmarkLLMConfig):
    if config.model_name == PRODUCTION_BRAIN_MODEL:
        return ProductionBrainAdapter(config)
    return BenchmarkBrainCopy(config)


@pytest.mark.parametrize("model_name", get_benchmark_models(), ids=get_benchmark_models())
def test_llm_brain_and_agent_benchmark(model_name: str, pytestconfig):
    config = BenchmarkLLMConfig.from_env(model_name)
    brain = build_brain(config)
    agent = BenchmarkFridayAgentCopy(config)

    try:
        try:
            brain.ping()
            agent.ping()
        except BenchmarkLLMUnavailable as exc:
            pytestconfig._llm_benchmark_summaries.append(build_skip_summary(model_name, str(exc)))
            pytest.skip(str(exc))

        evaluations = []
        for case in BENCHMARK_CASES:
            actual_brain = tuple(brain.classify_query(case.query))
            agent_result = agent.process(case.query)
            evaluations.append(
                evaluate_case(
                    model_name=model_name,
                    case=case,
                    actual_brain=actual_brain,
                    agent_result=agent_result,
                )
            )

        summary = build_model_summary(model_name, evaluations)
        pytestconfig._llm_benchmark_summaries.append(summary)

        if summary["failures"]:
            pytest.fail(summarize_failures(summary))
    finally:
        close = getattr(brain, "close", None)
        if callable(close):
            close()
