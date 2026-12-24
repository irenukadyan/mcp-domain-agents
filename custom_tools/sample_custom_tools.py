"""
Module: sample_custom_tools.py
Purpose:
    Example plug-and-play custom MCP tool plugin. Any function decorated with `@register_mcp_tool`
    in `custom_tools/` is automatically discovered by `DomainMCPServer` at startup.
"""

from src.mcp_server import register_mcp_tool

@register_mcp_tool(
    name="calculate_variance",
    description="Determines exact dollar variance between billed amount and approved amount."
)
def calculate_variance(billed_amount: float, approved_amount: float) -> dict:
    """Calculates billing variance for financial or medical claims auditing."""
    diff = round(float(billed_amount) - float(approved_amount), 2)
    return {
        "billed_amount": billed_amount,
        "approved_amount": approved_amount,
        "variance": diff,
        "status": "OVERBILLED" if diff > 0 else "MATCHED"
    }
