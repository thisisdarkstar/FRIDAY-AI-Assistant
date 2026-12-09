---
name: deep_research_pdf
description: Research a topic deeply across web sources and optionally generate a formatted PDF report or charts.
triggers:
  - research
  - deep research
  - create a pdf
  - pdf report
  - pdf doc
  - write a report
  - make a report
  - study and summarize
  - wikipedia
  - article
tools:
  - conduct_deep_research
  - search_wikipedia
  - extract_clean_article
escalate: true
---

1. For multi-source research or when the user asks for a PDF, report, or comprehensive summary on a topic, call `conduct_deep_research` directly instead of chaining manual web searches:
   - `topic`: concise, focused research subject.
   - `depth`: `"comprehensive"` (default) for reports/PDFs, `"quick"` for brief overviews.
   - `generate_pdf`: `true` if the user asked for a PDF, document, or report; otherwise `false`.
   - `generate_charts`: `true` only if the user asked for charts, graphs, or data visualizations.
2. For quick factual lookups on a known entity/concept, prefer `search_wikipedia`.
3. For reading a specific URL the user provided, use `extract_clean_article`.
4. After receiving the tool result, present a clear, concise summary to the user and include the generated PDF path if one was created.
