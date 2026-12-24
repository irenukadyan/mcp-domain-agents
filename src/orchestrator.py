"""
Module: orchestrator.py
Purpose:
    Top-level multi-industry agent orchestrator unifying Domain Packs, Dynamic RBAC resolution,
    extensible JSON-RPC MCP Server calls, On-Demand Skill loading, and the JSON-Handoff Supervisor.
"""

import json
from pathlib import Path
from src.llm_client import ResilientLLMClient
from src.mcp_server import DomainMCPServer
from src.skill_loader import OnDemandSkillLoader
from src.supervisor import MultiAgentSupervisor

class DomainAgentPlatform:
    """Config-driven, RBAC-governed multi-industry agentic orchestrator."""

    def __init__(self, domain_pack_dir: str, agents_cfg_path: str = "configs/agents.json"):
        pack_path = Path(domain_pack_dir)
        self.cfg = json.loads((pack_path / "config.json").read_text(encoding="utf-8"))
        self.domain_id = self.cfg["domain_id"]
        self.llm_cfg = self.cfg["llm_provider"]

        self.llm = ResilientLLMClient(self.llm_cfg)
        self.mcp = DomainMCPServer(self.cfg)
        self.skill_loader = OnDemandSkillLoader(self.cfg["skills_dir"])
        self.supervisor = MultiAgentSupervisor(
            self.llm,
            self.llm_cfg,
            agents_cfg_path=agents_cfg_path,
            pii_rules=self.cfg.get("pii_redaction_rules", [])
        )

    def execute_audit(self, entity_id: str, task: str, user_role: str = "auditor") -> dict:
        """Resolves dynamic role permissions, fetches authorized MCP docs, loads skills, and runs Supervisor."""
        allowed_doc_types = self.cfg.get("role_doc_permissions", {}).get(user_role, [])

        # 1. Discover MCP tools & fetch RBAC-filtered paginated documents via JSON-RPC
        _ = self.mcp.handle_rpc({"id": 1, "method": "tools/list"})
        doc_resp = self.mcp.handle_rpc({
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "read_paginated_docs",
                "arguments": {"entity_id": entity_id, "allowed_doc_types": allowed_doc_types, "offset": 0, "limit": 5}
            }
        })
        context_text = doc_resp["result"]["content"]
        if not context_text.strip():
            return {
                "domain": self.domain_id,
                "entity_id": entity_id,
                "specialist_handoff": {},
                "final_audit_report": f"ACCESS DENIED / NO AUTHORIZED DOCUMENTS for role '{user_role}'."
            }

        # 2. Load all domain skill playbooks from skills/ directory on demand
        skill_rules = self.skill_loader.load_all_skills()

        # 3. Run Multi-Agent Supervisor with PII redaction, XML sandboxing & strict JSON handoffs
        return self.supervisor.run_pipeline(self.domain_id, entity_id, context_text, skill_rules, task)
