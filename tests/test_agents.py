"""
Module: test_agents.py
Purpose:
    Deterministic unit tests verifying custom MCP tool plugin auto-discovery, dynamic RBAC filtering,
    PII redaction + XML sandboxing, and multi-skill directory loading.
"""

import json
from pathlib import Path
from src.mcp_server import DomainMCPServer
from src.skill_loader import OnDemandSkillLoader
from src.supervisor import MultiAgentSupervisor
from src.llm_client import ResilientLLMClient

def run_tests():
    hc_cfg = json.loads(Path("domain_packs/healthcare/config.json").read_text(encoding="utf-8"))
    mcp = DomainMCPServer(hc_cfg)

    # 1. Verify custom_tools/ plugin auto-discovery
    tools = mcp.handle_rpc({"id": 1, "method": "tools/list"})["result"]["tools"]
    tool_names = [t["name"] for t in tools]
    assert "calculate_variance" in tool_names

    # 2. Execute custom plugin tool via JSON-RPC
    var_res = mcp.handle_rpc({
        "id": 2,
        "method": "tools/call",
        "params": {"name": "calculate_variance", "arguments": {"billed_amount": 9850, "approved_amount": 9000}}
    })
    assert var_res["result"]["variance"] == 850.0 and var_res["result"]["status"] == "OVERBILLED"

    # 3. Dynamic RBAC filtering inside MCP server (auditor cannot read clinical_note)
    aud_docs = mcp.handle_rpc({
        "id": 3,
        "method": "tools/call",
        "params": {"name": "read_paginated_docs", "arguments": {"entity_id": "ME-001", "allowed_doc_types": ["lab_report", "itemized_bill"], "offset": 0, "limit": 5}}
    })
    assert aud_docs["result"]["returned_count"] == 2
    assert "P001_NOTE.md" not in aud_docs["result"]["content"]

    # 4. PII redaction & XML sandboxing inside Supervisor
    sup = MultiAgentSupervisor(ResilientLLMClient(hc_cfg["llm_provider"]), hc_cfg["llm_provider"], pii_rules=hc_cfg["pii_redaction_rules"])
    sandboxed = sup._sanitize_and_sandbox("Patient MRN-841277 | SSN 123-45-6789")
    assert "[REDACTED_MRN]" in sandboxed and "[REDACTED_SSN]" in sandboxed
    assert sandboxed.startswith("<untrusted_document>")

    # 5. Multi-skill directory auto-discovery
    assert "99284" in OnDemandSkillLoader("domain_packs/healthcare/skills").load_all_skills()
    assert "3-Way Match" in OnDemandSkillLoader("domain_packs/finance/skills").load_all_skills()

    print("ALL EXTENSIBLE MCP PLUGINS, SKILLS, RBAC & AGENT TESTS PASSED!")

if __name__ == "__main__":
    run_tests()
