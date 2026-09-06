"""
FRIDAY Sandbox & Self-Healing Tool Registrations for MCP Bridge.
"""

import logging
from typing import Any, Dict, List, Optional
from backend.sandbox.engine import sandbox_runtime
from backend.sandbox.self_healing import self_healing_synthesizer

logger = logging.getLogger(__name__)


async def create_and_heal_tool(
    tool_name: str,
    description: str,
    task_instructions: str,
    example_input: Optional[Dict[str, Any]] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Synthesize a new Python tool on-the-fly, test it in the isolated sandbox,
    self-heal any runtime errors automatically, and activate it immediately in FRIDAY.
    """
    return await self_healing_synthesizer.synthesize_and_heal_tool(
        tool_name=tool_name,
        description=description,
        task_instructions=task_instructions,
        example_input=example_input
    )


def execute_sandboxed_python(
    code: str,
    timeout_seconds: int = 25,
    auto_install_deps: bool = True,
    **kwargs
) -> Dict[str, Any]:
    """
    Execute arbitrary Python code safely inside an isolated subprocess sandbox.
    Captures stdout, stderr, and return values, and automatically installs missing libraries via pip.
    """
    res = sandbox_runtime.run_code(
        code=code,
        timeout_seconds=timeout_seconds,
        auto_install_deps=auto_install_deps
    )
    return res.to_dict()


def list_sandboxed_tools(**kwargs) -> Dict[str, Any]:
    """List all dynamically synthesized, healed, and active tools."""
    return self_healing_synthesizer.list_active_dynamic_tools()


def register_sandbox_tools(bridge: Any) -> None:
    """Register sandbox & dynamic self-healing tools into MCP bridge."""
    bridge.register_manual_tool(
        name="create_and_heal_tool",
        description="Autonomous Tool Creation: When a specific capability or tool is missing, dynamically synthesize a custom Python tool, verify and self-heal it in an isolated sandbox, and activate it immediately in FRIDAY.",
        input_schema={
            "type": "object",
            "properties": {
                "tool_name": {
                    "type": "string",
                    "description": "Short snake_case name for the new tool (e.g. 'scrape_product_prices', 'generate_qr_code', 'calculate_compound_interest')"
                },
                "description": {
                    "type": "string",
                    "description": "Clear explanation of what the tool accomplishes"
                },
                "task_instructions": {
                    "type": "string",
                    "description": "Detailed implementation logic, libraries to use, edge cases, and expected return dictionary structure"
                },
                "example_input": {
                    "type": "object",
                    "description": "Sample dictionary of arguments to pass during the sandbox verification test"
                }
            },
            "required": ["tool_name", "description", "task_instructions"]
        },
        handler=create_and_heal_tool,
        server_name="sandbox"
    )

    bridge.register_manual_tool(
        name="execute_sandboxed_python",
        description="Execute arbitrary Python code in an isolated subprocess sandbox with automatic dependency installation (pip) and output capture.",
        input_schema={
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "Complete Python script to run inside the sandbox"
                },
                "timeout_seconds": {
                    "type": "integer",
                    "default": 25,
                    "description": "Maximum execution time in seconds"
                },
                "auto_install_deps": {
                    "type": "boolean",
                    "default": True,
                    "description": "Whether to auto-install missing packages via pip when ModuleNotFoundError is encountered"
                }
            },
            "required": ["code"]
        },
        handler=execute_sandboxed_python,
        server_name="sandbox"
    )

    bridge.register_manual_tool(
        name="list_sandboxed_tools",
        description="List all dynamically synthesized, healed, and active custom tools created on-the-fly.",
        input_schema={"type": "object", "properties": {}},
        handler=list_sandboxed_tools,
        server_name="sandbox"
    )
