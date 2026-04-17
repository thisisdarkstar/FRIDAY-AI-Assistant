# LLM Brain + Agent Benchmark

## Objective
Test and compare both the benchmark-local brain copy and the benchmark-local agent copy across three LLM models on natural conversation-style queries without executing real tools.

## Models to Test
1. `qwen2.5-1.5b-instruct`

(Other models can be tested manually by setting LLM_BENCHMARK_MODELS environment variable)

## Test Approach

### What Gets Tested
- The benchmark-local brain copy classifies each query into canonical intent strings like `open_app chrome`, `system set volume to 50`, or `general how are you`
- The benchmark-local agent copy runs the same queries through dry-run routing and produces safe responses plus intended action lines
- We compare expected results, brain accuracy, agent accuracy, and brain-vs-agent agreement
- **NO real tools are executed** - app control, system control, screenshots, and file operations stay in dry-run mode

### Test Categories
1. **Simple Commands** - Single action: open app, close app, volume, brightness
2. **Window Management** - Tabs, minimize, maximize, switch apps
3. **System Queries** - Time, date, system info
4. **General Conversation** - Greetings, knowledge questions, capability prompts
5. **Multi-Intent** - Multiple actions in one query with `and`, `then`, and commas
6. **Polite / Noisy Inputs** - Voice-like phrasing, articles, courtesy words
7. **False-Positive Traps** - Command-looking explanation questions that should stay conversational

### Expected Output Format
Each model run emits:
- Per-case pass/fail evaluation
- Brain accuracy
- Agent accuracy
- Brain-vs-agent agreement on actionable queries
- Multi-intent exact-match rate
- False-positive rate on conversational and ambiguous prompts
- Machine-readable JSON summary in pytest terminal output

## Running the Tests
```bash
cd G:\Ai_Agents\python_ai_agent
pyenv\Scripts\python -m pytest tests/test_llm_benchmark.py -v
```

## Comparison Metrics
- Brain accuracy: Percentage of queries with correct benchmark-brain outputs
- Agent accuracy: Percentage of queries with correct dry-run actions and response shape
- Category breakdown: How each category performs
- Model comparison: Side-by-side results
- Agreement: How often the agent copy matches the brain copy on actionable prompts
