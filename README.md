# mcp-domain-agents

A plug-and-play, config-driven **Multi-Agent Supervisor & Model Context Protocol (MCP) Orchestration** framework. Product teams can launch new domain agents (Healthcare, Finance AP, Legal, Insurance), add custom MCP tool plugins, and customize agent personas purely via declarative JSON/Markdown files—with zero edits to core orchestration code.

---

## 1. Extensible Architecture & Plugin Structure

```text
mcp-domain-agents/
├── configs/
│   └── agents.json               # Declarative Agent Personas, model tiers & JSON handoff schemas
├── custom_tools/
│   └── sample_custom_tools.py    # Drop-in custom MCP tool plugins via @register_mcp_tool
├── domain_packs/
│   ├── healthcare/               # Healthcare Domain Pack (config.json + skills/*.md)
│   └── finance/                  # Finance AP Domain Pack (config.json + skills/*.md)
├── src/
│   ├── orchestrator.py           # Dynamic RBAC resolver + MCP/Skill/Supervisor coordinator
│   ├── mcp_server.py             # JSON-RPC 2.0 MCP Server with plugin auto-discovery & pagination
│   ├── skill_loader.py           # Auto-discovers and injects Markdown playbooks on demand
│   ├── supervisor.py             # Specialist -> Auditor pipeline with PII redaction & XML sandboxing
│   └── llm_client.py             # Config-driven pooled HTTP client with jittered 429 retries
├── Dockerfile                    # Production container running unit tests during image build
└── tests/test_agents.py          # Automated verification suite
```

---

## 2. How Teams Extend Without Changing Core Code
* **Add a New Domain:** Copy `domain_packs/healthcare/` to `domain_packs/legal/`, update `config.json` (RBAC roles, PII regex rules, LLM URL), and drop `.md` playbooks into `skills/`.
* **Add Custom MCP Tools:** Drop any Python function decorated with `@register_mcp_tool(name, description)` into `custom_tools/`—it is auto-discovered at startup.
* **Customize Agent Prompts & Models:** Edit `configs/agents.json` to adjust agent personas or model tiers without touching `src/supervisor.py`.
* **Connect Upstream Repo 1 Data:** Set `"use_upstream_if_available": true` in `config.json` to query live Markdown ingested by [`multimodal-doc-ingest`](https://github.com).

---

## 3. How to Run & Push

```bash
# 1. Configure API key (or point domain_packs/*/config.json to local vLLM/Ollama)
cp .env.example .env

# 2. Run automated unit tests
python -m tests.test_agents

# 3. Run multi-industry agent demo
python quickstart.py
```
## 5. Enterprise Production Hardening Checklist
* **Remote MCP Transport (SSE / Streamable HTTP):** Upgrade the in-process `DomainMCPServer` to run over **MCP Streamable HTTP / SSE** with per-tool OAuth scopes when connecting external enterprise ERP/EHR servers.
* **Human-in-the-Loop (HITL) Approval Gates:** Add a pause-and-resume approval hook in `src/supervisor.py` before high-impact financial payouts (`> $10,000`) or clinical claim submissions execute.
* **Agent Observability:** Export per-agent latency, token spend, and JSON handoff validation metrics to **OpenTelemetry / Langfuse**.
