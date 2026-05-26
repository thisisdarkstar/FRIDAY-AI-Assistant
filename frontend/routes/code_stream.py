"""Streaming code generation via SSE."""

from __future__ import annotations

import json
import logging
import time

from flask import Blueprint, Response, request, stream_with_context

logger = logging.getLogger(__name__)


def create_code_stream_blueprint() -> Blueprint:
    blueprint = Blueprint("code_stream", __name__)

    @blueprint.route("/api/code/stream", methods=["POST"])
    def stream_code():
        data = request.get_json(silent=True) or {}
        query = (data.get("query") or "").strip()
        if not query:
            return Response(
                f"event: error\ndata: {json.dumps({'error': 'No query'})}\n\n",
                mimetype="text/event-stream",
                headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
            )

        from backend.core.coding_agent import CodingAgent

        agent = CodingAgent()
        language = agent._detect_language(query)

        def generate():
            yield f"event: meta\ndata: {json.dumps({'language': language})}\n\n"

            try:
                plan_tokens = []
                for token in agent.llm_stream(
                    system=_plan_system_prompt(),
                    user=_plan_user_prompt(query),
                    model=agent._cfg.plan_model,
                    temperature=0.3,
                    max_tokens=512,
                ):
                    plan_tokens.append(token)
                    yield f"event: plan\ndata: {json.dumps({'token': token})}\n\n"

                plan_text = "".join(plan_tokens)
                yield f"event: plan_done\ndata: {json.dumps({'plan': plan_text[:200]})}\n\n"

                code_tokens = []
                for token in agent.llm_stream(
                    system=_generate_system_prompt(),
                    user=_generate_user_prompt(query, plan_text, language),
                    model=agent._cfg.model,
                    temperature=agent._cfg.temperature,
                    max_tokens=agent._cfg.max_tokens,
                ):
                    code_tokens.append(token)
                    yield f"event: code\ndata: {json.dumps({'token': token})}\n\n"

                code = "".join(code_tokens)
                code = agent._strip_markdown_fences(code)
                yield f"event: code_done\ndata: {json.dumps({'code': code})}\n\n"

            except Exception as exc:
                logger.exception("Streaming code generation failed")
                yield f"event: error\ndata: {json.dumps({'error': str(exc)})}\n\n"

            yield "event: done\ndata: {}\n\n"

        return Response(
            stream_with_context(generate()),
            mimetype="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    return blueprint


# Copy of relevant prompts to avoid circular imports
def _plan_system_prompt() -> str:
    return """You are a senior software architect. Given a coding task, return a clear
implementation plan in markdown. Keep it concise - a few sentences and the file list is enough."""


def _plan_user_prompt(query: str) -> str:
    return f"Plan the implementation for: {query}"


def _generate_system_prompt() -> str:
    return """You are an expert programmer. Generate working code for the requested task.
Return raw code only. No explanations, no markdown fences."""


def _generate_user_prompt(query: str, plan: str, language: str) -> str:
    return f"Task: {query}\n\nPlan: {plan}\n\nLanguage: {language}\nGenerate the complete code."
