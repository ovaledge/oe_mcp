"""Plugin package manifests stay parseable and point at expected paths."""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def _load(rel: str) -> dict:
    path = REPO_ROOT / rel
    assert path.is_file(), f"missing {rel}"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


_GATEWAY = "https://mcpgateway.ovaledge.cloud/mcp"
_AGENT_PLUGINS_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
_AGENT_MCP_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"


def test_claude_plugin_manifest_and_mcp_url() -> None:
    plugin = _load("plugins/claude-ovaledge/.claude-plugin/plugin.json")
    assert plugin["name"] == "ovaledge"
    assert plugin["userConfig"]["mcp_url"]["default"] == _GATEWAY
    mcp = _load("plugins/claude-ovaledge/.mcp.json")
    server = mcp["mcpServers"]["ovaledge"]
    assert server["type"] == "http"
    assert server["url"] == _GATEWAY
    skill = REPO_ROOT / "plugins/claude-ovaledge/skills/ovaledge-mcp-workflows/SKILL.md"
    assert skill.is_file()
    skill_text = skill.read_text(encoding="utf-8")
    assert "docs://ovaledge/mcp_workflows" in skill_text
    assert _GATEWAY in skill_text
    readme = REPO_ROOT / "plugins/claude-ovaledge/README.md"
    assert readme.is_file()
    readme_text = readme.read_text(encoding="utf-8")
    assert "https://mcpgateway.ovaledge.cloud/mcp" in readme_text
    lowered = readme_text.lower()
    for banned in (
        "install",
        "shell",
        ".mcp.json",
        "secret",
        "credential",
        "claude plugin",
        "--plugin-dir",
    ):
        assert banned not in lowered
    assert (REPO_ROOT / "plugins/claude-ovaledge/LICENSE").is_file()
    assert (REPO_ROOT / "plugins/claude-ovaledge/.claude-plugin/icon.png").is_file()


def test_codex_plugin_manifest_uses_streamable_http() -> None:
    plugin = _load("plugins/codex-ovaledge/plugin.json")
    assert plugin["name"] == "ovaledge"
    assert plugin["$schema"] == _AGENT_PLUGINS_SCHEMA
    interface = plugin["extensions"]["com.openai"]["interface"]
    assert len(interface["shortDescription"]) <= 30
    assert interface["websiteURL"] == "https://www.ovaledge.com"
    assert interface["supportURL"] == "https://support.ovaledge.com"
    assert interface["privacyPolicyURL"] == "https://www.ovaledge.com/privacy"
    assert interface["termsOfServiceURL"] == "https://www.ovaledge.com/eula"
    assert interface["composerIcon"] == "./assets/icon.png"
    assert interface["logo"] == "./assets/logo.png"
    review = plugin["extensions"]["com.openai"]["review"]["test_cases"]
    assert len(review["positive"]) == 5
    assert len(review["negative"]) == 3
    mcp = _load("plugins/codex-ovaledge/mcp.json")
    assert mcp["$schema"] == _AGENT_MCP_SCHEMA
    server = mcp["mcpServers"]["ovaledge"]
    assert server["type"] == "streamable-http"
    assert server["url"] == _GATEWAY
    auth = server["extensions"]["com.openai"]["auth"]
    assert auth["type"] == "oauth"
    assert auth["authorizationUrl"] == "https://mcpgateway.ovaledge.cloud/authorize"
    assert auth["tokenUrl"] == "https://mcpgateway.ovaledge.cloud/token"
    assert auth["registrationUrl"] == "https://mcpgateway.ovaledge.cloud/register"
    assert auth["client"]["mode"] == "dcr"
    skill = REPO_ROOT / "plugins/codex-ovaledge/skills/ovaledge-mcp-workflows/SKILL.md"
    skill_text = skill.read_text(encoding="utf-8")
    assert _GATEWAY in skill_text
    assert "AUTH_MODE" not in skill_text
    assert "stdio" not in skill_text
    assert "X-OvalEdge-" not in skill_text
    for rel in (
        "plugins/codex-ovaledge/assets/icon.png",
        "plugins/codex-ovaledge/assets/logo.png",
        "plugins/codex-ovaledge/README.md",
        "plugins/codex-ovaledge/LICENSE",
    ):
        assert (REPO_ROOT / rel).is_file(), f"missing {rel}"


def test_copilot_plugin_manifest_uses_streamable_http() -> None:
    plugin = _load("plugins/copilot-ovaledge/plugin.json")
    assert plugin["name"] == "ovaledge"
    assert plugin["$schema"] == _AGENT_PLUGINS_SCHEMA
    mcp = _load("plugins/copilot-ovaledge/mcp.json")
    assert mcp["$schema"] == _AGENT_MCP_SCHEMA
    server = mcp["mcpServers"]["ovaledge"]
    assert server["type"] == "streamable-http"
    assert server["url"] == _GATEWAY
    skill = REPO_ROOT / "plugins/copilot-ovaledge/skills/ovaledge-mcp-workflows/SKILL.md"
    assert skill.is_file()
    text = skill.read_text(encoding="utf-8")
    assert "docs://ovaledge/mcp_workflows" in text
    assert "8790" in text


def test_m365_copilot_package_points_at_gateway() -> None:
    manifest = _load("plugins/copilot-m365/appPackage/manifest.json")
    assert manifest["version"] == "2.0.1"
    connector = manifest["agentConnectors"][0]
    remote = connector["toolSource"]["remoteMcpServer"]
    assert remote["mcpServerUrl"] == _GATEWAY
    skill = (
        REPO_ROOT / "plugins/copilot-m365/appPackage/skills/ovaledge-mcp-workflows/SKILL.md"
    )
    assert skill.is_file()


def test_repo_marketplaces_point_at_plugin_packages() -> None:
    claude = _load(".claude-plugin/marketplace.json")
    assert claude["plugins"][0]["source"] == "./plugins/claude-ovaledge"
    agents = _load(".agents/plugins/marketplace.json")
    assert agents["plugins"][0]["source"]["path"] == "./plugins/codex-ovaledge"
    copilot = _load(".github/plugin/marketplace.json")
    assert copilot["name"] == "ovaledge-mcp"
    assert copilot["plugins"][0]["source"] == "./plugins/copilot-ovaledge"
