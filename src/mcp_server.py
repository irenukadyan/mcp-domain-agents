"""
Module: mcp_server.py
Purpose:
    Extensible JSON-RPC 2.0 Model Context Protocol (MCP) Server:
      - Provides a `@register_mcp_tool` decorator and auto-discovers any custom user tools
        dropped into `custom_tools/` with zero changes to core server code.
      - Enforces dynamic document-group RBAC (`allowed_doc_types`) and pagination (`offset`, `limit`)
        on built-in entity manifest and document reader tools.
      - Connects seamlessly to upstream Repo 1 (`ingest_catalog.db`) when enabled, or falls back
        to standalone Domain Pack sample documents.
"""

import importlib
import pkgutil
import sqlite3
from pathlib import Path
from typing import Callable

# Global plugin registry populated automatically via @register_mcp_tool
CUSTOM_MCP_TOOLS: dict[str, dict] = {}

def register_mcp_tool(name: str, description: str):
    """Decorator allowing engineers to register custom MCP tools from `custom_tools/`."""
    def decorator(func: Callable):
        CUSTOM_MCP_TOOLS[name] = {"name": name, "description": description, "handler": func}
        return func
    return decorator

class DomainMCPServer:
    """JSON-RPC 2.0 MCP Server supporting built-in paginated docs and plug-and-play custom tools."""

    def __init__(self, cfg: dict, custom_tools_pkg: str = "custom_tools"):
        self.cfg = cfg
        self.domain_id = cfg["domain_id"]
        self.docs: dict[str, dict] = self._load_documents()
        self._discover_custom_tools(custom_tools_pkg)

    def _discover_custom_tools(self, pkg_name: str):
        """Auto-imports all Python modules inside `custom_tools/` to register user MCP plugins."""
        pkg_path = Path(pkg_name)
        if pkg_path.exists():
            for _, mod_name, _ in pkgutil.iter_modules([str(pkg_path)]):
                importlib.import_module(f"{pkg_name}.{mod_name}")

    def _load_documents(self) -> dict[str, dict]:
        """Loads canonical Markdown from Repo 1's SQLite catalog if enabled, else loads Domain Pack samples."""
        up_cfg = self.cfg.get("upstream_source", {})
        db_path = Path(up_cfg.get("ingest_catalog_db", ""))

        if up_cfg.get("use_upstream_if_available", False) and db_path.exists():
            conn = sqlite3.connect(db_path)
            cur = conn.cursor()
            cur.execute("SELECT filename, doc_type, md_path FROM ingested_docs")
            rows = cur.fetchall()
            conn.close()

            repo1_root = db_path.resolve().parent.parent
            loaded = {}
            for fn, dt, mp in rows:
                resolved = Path(mp) if Path(mp).is_absolute() else (repo1_root / mp)
                if resolved.exists():
                    loaded[fn] = {"doc_type": dt or "general", "content": resolved.read_text(encoding="utf-8")}
            if loaded:
                return loaded

        return self.cfg.get("sample_documents", {})

    def handle_rpc(self, request: dict) -> dict:
        """Executes standard JSON-RPC 2.0 `tools/list` and `tools/call` requests."""
        rpc_id = request.get("id", 1)
        method = request.get("method")
        params = request.get("params", {})

        if method == "tools/list":
            built_in = [
                {"name": "get_entity_manifest", "description": "Lists authorized documents for an entity."},
                {"name": "read_paginated_docs", "description": "Reads RBAC-filtered paginated documents (offset, limit)."}
            ]
            plugins = [{"name": t["name"], "description": t["description"]} for t in CUSTOM_MCP_TOOLS.values()]
            return {"jsonrpc": "2.0", "id": rpc_id, "result": {"tools": built_in + plugins}}

        if method == "tools/call":
            tool_name = params.get("name")
            args = params.get("arguments", {})

            # Dispatch to user-registered custom MCP tool plugin if matched
            if tool_name in CUSTOM_MCP_TOOLS:
                res = CUSTOM_MCP_TOOLS[tool_name]["handler"](**args)
                return {"jsonrpc": "2.0", "id": rpc_id, "result": res}

            allowed_types = args.get("allowed_doc_types", [])
            authorized = [
                (fn, m["content"])
                for fn, m in self.docs.items()
                if not allowed_types or m.get("doc_type") in allowed_types
            ]

            if tool_name == "get_entity_manifest":
                return {
                    "jsonrpc": "2.0",
                    "id": rpc_id,
                    "result": {
                        "domain": self.domain_id,
                        "authorized_doc_count": len(authorized),
                        "filenames": [fn for fn, _ in authorized]
                    }
                }

            if tool_name == "read_paginated_docs":
                offset, limit = int(args.get("offset", 0)), int(args.get("limit", 5))
                slice_items = authorized[offset:offset + limit]
                content = "\n\n---\n\n".join(f"=== {fn} ===\n{txt}" for fn, txt in slice_items)
                return {
                    "jsonrpc": "2.0",
                    "id": rpc_id,
                    "result": {
                        "uri": f"domain://entities/{args.get('entity_id', 'ME-001')}/docs?offset={offset}&limit={limit}",
                        "returned_count": len(slice_items),
                        "has_more": (offset + limit) < len(authorized),
                        "content": content
                    }
                }

        return {"jsonrpc": "2.0", "id": rpc_id, "error": {"code": -32601, "message": f"Unknown MCP method: {method}"}}
