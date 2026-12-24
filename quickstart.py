"""
Script: quickstart.py
Purpose:
    Demonstrates hot-swapping between Healthcare (CMS-1500 Audit, role='physician') and
    Finance AP (3-Way Match Audit, role='auditor') using one shared agent codebase,
    declarative agent personas (`configs/agents.json`), JSON-RPC MCP tools, and JSON handoffs.
"""

from src import DomainAgentPlatform

def main():
    scenarios = [
        ("domain_packs/healthcare", "physician"),
        ("domain_packs/finance", "auditor"),
    ]

    for pack, role in scenarios:
        print("\n============================================================")
        print(f" RUNNING MULTI-AGENT SUPERVISOR: {pack.upper()} (Role: {role})")
        print("============================================================")
        platform = DomainAgentPlatform(pack)
        res = platform.execute_audit(
            "ME-001",
            "Perform a complete compliance and billing audit across all authorized documents.",
            user_role=role
        )
        print("Specialist JSON Handoff:", res["specialist_handoff"])
        print("\nFinal Audit Report:\n", res["final_audit_report"])

if __name__ == "__main__":
    main()
