"""Pytest hooks for benchmark result summaries."""

from __future__ import annotations

from tests.llm_benchmark_support import format_category_table, format_overview_table, make_machine_summary


def pytest_configure(config):
    if not hasattr(config, "_llm_benchmark_summaries"):
        config._llm_benchmark_summaries = []


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    summaries = getattr(config, "_llm_benchmark_summaries", [])
    if not summaries:
        return

    terminalreporter.section("LLM Brain + Agent Benchmark", sep="=")
    terminalreporter.write_line(format_overview_table(summaries))

    for summary in summaries:
        terminalreporter.write_line("")
        terminalreporter.write_line(f"Model: {summary['model_name']}")
        if summary.get("status") != "completed":
            terminalreporter.write_line(f"Skipped: {summary.get('reason', 'unknown reason')}")
            terminalreporter.write_line(f"JSON: {make_machine_summary(summary)}")
            continue

        terminalreporter.write_line(format_category_table(summary))
        terminalreporter.write_line(f"JSON: {make_machine_summary(summary)}")
