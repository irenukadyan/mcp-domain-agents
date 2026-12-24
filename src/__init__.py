"""
Package: src (mcp-domain-agents)
Purpose:
    Public package exports for the plug-and-play Multi-Agent Supervisor & MCP Orchestration framework.
"""

from src.orchestrator import DomainAgentPlatform
from src.mcp_server import DomainMCPServer, register_mcp_tool

__all__ = ["DomainAgentPlatform", "DomainMCPServer", "register_mcp_tool"]
