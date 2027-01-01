"""Agent-Ready Standard v1.0 regression tests for Townlight Access."""

from __future__ import annotations

import contextlib
import json
import os
from pathlib import Path
from typing import Any
from urllib import robotparser

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from townlight_core import __version__ as CORE_VERSION
from townlight_core.agent_ready import load_policy_from_env

from townlight_access import __version__
from townlight_access.agent_ready import (
    ENV_PREFIX,
    PUBLIC_ROUTES,
    mount_access_agent_ready,
    require_agent_operator,
    resolve_agent_access_path,
)
from townlight_access.main import _token_matches, app


@contextlib.contextmanager
def _trusted_token(value: str):
    previous = os.environ.get("TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN")
    os.environ["TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN"] = value
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop("TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN", None)
        else:
            os.environ["TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN"] = previous

REPO_ROOT = Path(__file__).resolve().parents[1]
OPERATOR_HEADERS = {"X-Townlight-Access-Write-Token": "test-write-token"}
REVIEW_PAYLOAD = {
    "title": "Budget hearing notice",
    "body": "Residents may ask for help before the hearing.",
    "has_alt_text": True,
    "language": "en",
}
PUBLIC_POST_ROUTES = {
    "/api/v1/townlight_access/analyze": REVIEW_PAYLOAD,
    "/api/v1/townlight_access/plain-language": {"text": "Remit payment prior to the deadline."},
    "/api/v1/townlight_access/language-variant": {"text": "Hello", "language": "es"},
    "/api/v1/townlight_access/forms": {
        "form_name": "Housing application",
        "fields": ["name"],
    },
    "/api/v1/townlight_access/publishing-workflow": {"title": "Budget notice"},
    "/api/v1/townlight_access/ada-title-ii": {
        "service_area": "Public works",
        "has_coordinator_review": True,
    },
    "/api/v1/townlight_access/tagged-pdf": {"heading_levels": [1, 2]},
    "/api/v1/townlight_access/export": {"title": "Budget notice", "format": "html"},
}
PUBLIC_GET_ROUTES = (
    "/health",
    "/",
    "/ready",
    "/api/v1/townlight_access/readiness",
    "/api/v1/townlight_access/integration-contracts",
    "/townlight_access",
)


@pytest.fixture(autouse=True)
def _reset_agent_policy() -> Any:
    store = app.state.agent_access_store
    store.update_policy(
        public_agents_enabled=True,
        ai_training_allowed=False,
        delegated_agents_enabled=False,
        rate_limit_per_minute=60,
    )
    yield
    store.update_policy(
        public_agents_enabled=True,
        ai_training_allowed=False,
        delegated_agents_enabled=False,
        rate_limit_per_minute=60,
    )


def _client(ip: str = "198.51.100.20") -> TestClient:
    return TestClient(app, client=(ip, 50000))


def _operator_client() -> TestClient:
    return TestClient(app, client=("127.0.0.1", 50000))


def test_discovery_endpoints_and_public_openapi() -> None:
    client = _client("198.51.100.21")
    health = client.get("/health")
    assert health.status_code == 200
    payload = health.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "townlight_access"
    assert payload["version"] == __version__
    assert payload["townlight_core_version"] == CORE_VERSION

    robots = client.get("/robots.txt")
    assert robots.status_code == 200
    robots_text = robots.text
    assert "# ForkCommons Agent-Ready Standard v1.0" in robots_text
    assert "Content-Signal: search=yes, ai-input=yes, ai-train=no" in robots_text
    assert robots_text.index("Allow:") < robots_text.index("Disallow:")

    parser = robotparser.RobotFileParser()
    parser.parse(robots_text.splitlines())
    assert parser.can_fetch("*", "/health")
    assert parser.can_fetch("*", "/llms.txt")
    assert parser.can_fetch("*", "/townlight_access")
    assert parser.can_fetch("*", "/ready")
    assert parser.can_fetch("*", "/api/v1/townlight_access/readiness")
    assert parser.can_fetch("*", "/api/v1/townlight_access/integration-contracts")
    assert parser.can_fetch("*", "/api/v1/public/openapi.json")
    assert not parser.can_fetch("*", "/townlight_access/staff")
    assert not parser.can_fetch("*", "/api/v1/townlight_access/review")
    assert not parser.can_fetch("*", "/api/v1/townlight_access/reviews")
    assert not parser.can_fetch("*", "/api/v1/townlight_access/reviews/r-001")
    assert not parser.can_fetch("*", "/api/v1/agent/mcp")
    assert not parser.can_fetch("*", "/openapi.json")
    assert not parser.can_fetch("*", "/docs")
    assert not parser.can_fetch("*", "/redoc")

    llms = client.get("/llms.txt")
    assert llms.status_code == 200
    assert "Townlight Access" in llms.text
    assert __version__ in llms.text
    for route in PUBLIC_ROUTES:
        assert route in llms.text
    for route in PUBLIC_POST_ROUTES:
        assert f"- POST `{route}`\n" in llms.text, route
        assert f"- `{route}`\n" not in llms.text, route
    assert "operator controls are API-only on unreleased `main`, dedicated UI/CLI pending" in llms.text
    assert "Policy changes and token administration" in llms.text
    assert "Municipal publication windows" not in llms.text
    assert "host module supplies operator UI controls" not in llms.text
    assert "## Operator Control Surface Status" in llms.text
    assert "Turning public agent access off also returns 403" in llms.text
    assert "Staff workspace and persisted accessibility review routes" in llms.text
    assert "The write token (`X-Townlight-Access-Write-Token`) guards all four persistence routes" in llms.text
    assert "API docs (`/openapi.json`, `/docs`, `/redoc`) are blocked for agent Bearer tokens." in llms.text

    public_openapi = client.get("/api/v1/public/openapi.json")
    assert public_openapi.status_code == 200
    schema = public_openapi.json()
    assert set(schema["paths"]) == set(PUBLIC_GET_ROUTES)
    assert "securitySchemes" not in schema.get("components", {})
    for item in schema["paths"].values():
        for operation in item.values():
            assert "security" not in operation
    for private_path in (
        "/townlight_access/staff",
        "/api/v1/townlight_access/review",
        "/api/v1/townlight_access/reviews",
        "/api/v1/townlight_access/reviews/{review_id}",
        "/api/v1/townlight_access/reviews/{review_id}/records-export",
        "/api/v1/agent/policy",
        "/api/v1/agent/tokens",
        "/api/v1/agent/audit",
        "/api/v1/agent/mcp",
    ):
        assert private_path not in schema["paths"], private_path
    for post_only_public in PUBLIC_POST_ROUTES:
        assert post_only_public not in schema["paths"], post_only_public

    full_paths = app.openapi()["paths"]
    for route in PUBLIC_ROUTES:
        assert route in full_paths, f"runtime app missing public route {route}"

    static_llms = (REPO_ROOT / "docs" / "llms.txt").read_text(encoding="utf-8")
    assert llms.text.splitlines() == static_llms.splitlines()
    static_api = (REPO_ROOT / "docs" / "AGENT-API.md").read_text(encoding="utf-8")
    for route in PUBLIC_ROUTES:
        assert route in static_llms
        assert route in static_api
    for route in PUBLIC_POST_ROUTES:
        assert f"- POST `{route}`\n" in static_llms, route
        assert f"- `{route}`\n" not in static_llms, route
    assert "Municipal publication windows" not in static_llms
    assert "Policy changes and token administration" in static_llms
    assert "## Operator Control Surface Status" in static_llms
    assert "townlight_core_version" in static_api
    assert "1.3.0.dev7" in static_api
    assert "TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN" in static_api
    assert "townlight-access.json" in static_api

    manifest = json.loads((REPO_ROOT / "install-manifest.json").read_text(encoding="utf-8"))
    assert manifest["product"] == "Townlight Access"
    assert manifest["version"] == "1.13.0.3"
    assert manifest["agent_readiness_level"] == 1
    assert manifest["unreleased_main_level"] == 3
    assert manifest["public_endpoints"]["api_base"] == "/api/v1/townlight_access"
    windows = manifest["platforms"][0]
    assert "townlight-windows-v1.13.0.3" in windows["download_url"]
    assert "townlight-windows-v1.13.0.3" in windows["checksums_url"]
    assert "-PassThru" in windows["headless_bootstrap"]
    assert "exit $p.ExitCode" in windows["headless_bootstrap"]
    assert "API docs (/openapi.json, /docs, /redoc); agent tokens blocked" in manifest[
        "human_only_gates"
    ]


def test_public_agents_off_switch_and_staff_routes_still_work() -> None:
    public_client = _client("198.51.100.22")
    operator_client = _operator_client()
    assert public_client.get("/").status_code == 200
    assert public_client.get("/townlight_access").status_code == 200
    assert public_client.get("/ready").status_code == 200
    assert public_client.get("/health").status_code == 200
    assert public_client.get("/robots.txt").status_code == 200

    policy = operator_client.put(
        "/api/v1/agent/policy",
        headers=OPERATOR_HEADERS,
        json={"public_agents_enabled": False},
    )
    assert policy.status_code == 200, policy.text
    assert policy.json()["public_agents_enabled"] is False

    robots = public_client.get("/robots.txt")
    assert robots.status_code == 200
    assert "Content-Signal: search=no, ai-input=no, ai-train=no" in robots.text
    assert "Disallow: /" in robots.text

    for path in (
        "/llms.txt",
        "/api/v1/public/openapi.json",
        "/",
        "/ready",
        "/api/v1/townlight_access/readiness",
        "/api/v1/townlight_access/integration-contracts",
        "/townlight_access",
    ):
        response = public_client.get(path)
        assert response.status_code == 403, path
        assert response.json()["error"]["code"] == "public_agents_disabled"

    for path, payload in PUBLIC_POST_ROUTES.items():
        response = public_client.post(path, json=payload)
        assert response.status_code == 403, path
        assert response.json()["error"]["code"] == "public_agents_disabled"

    assert public_client.get("/health").status_code == 200
    assert public_client.get("/robots.txt").status_code == 200

    # Staff workspace and persistence routes remain reachable when public agents are off.
    staff_page = public_client.get("/townlight_access/staff")
    assert staff_page.status_code == 200
    saved = public_client.post(
        "/api/v1/townlight_access/review",
        headers=OPERATOR_HEADERS,
        json=REVIEW_PAYLOAD,
    )
    assert saved.status_code == 200, saved.text
    review_id = saved.json()["review_id"]
    assert review_id

    # All four persistence routes require the write token even when OFF.
    assert public_client.get("/api/v1/townlight_access/reviews").status_code == 403
    assert public_client.get(f"/api/v1/townlight_access/reviews/{review_id}").status_code == 403
    listed = public_client.get("/api/v1/townlight_access/reviews", headers=OPERATOR_HEADERS)
    assert listed.status_code == 200, listed.text
    assert any(item["review_id"] == review_id for item in listed.json()["reviews"])
    fetched = public_client.get(
        f"/api/v1/townlight_access/reviews/{review_id}", headers=OPERATOR_HEADERS
    )
    assert fetched.status_code == 200, fetched.text
    exported = public_client.post(
        f"/api/v1/townlight_access/reviews/{review_id}/records-export",
        headers=OPERATOR_HEADERS,
    )
    assert exported.status_code == 200, exported.text

    # The staff page still loads when OFF and reports that readiness/contracts status is unavailable.
    staff_html = public_client.get("/townlight_access/staff").text
    assert "Status is not available. Public access is off or busy." in staff_html
    assert staff_html.count("if (!response.ok)") >= 2
    assert public_client.get("/api/v1/townlight_access/readiness").status_code == 403
    assert public_client.get("/api/v1/townlight_access/integration-contracts").status_code == 403


def test_public_rate_limit_and_health_exemption() -> None:
    operator_client = _operator_client()
    policy = operator_client.put(
        "/api/v1/agent/policy",
        headers=OPERATOR_HEADERS,
        json={"rate_limit_per_minute": 1},
    )
    assert policy.status_code == 200

    client = _client("198.51.100.23")
    first = client.get("/townlight_access")
    assert first.status_code == 200
    second = client.get("/townlight_access")
    assert second.status_code == 429
    assert int(second.headers["retry-after"]) >= 1
    assert second.json()["error"]["code"] == "public_rate_limited"
    assert client.get("/health").status_code == 200
    assert client.get("/robots.txt").status_code == 200

    # Discovery and public routes (including public compute POST routes) share one bucket.
    for path in (
        "/llms.txt",
        "/api/v1/public/openapi.json",
        "/",
        "/ready",
        "/api/v1/townlight_access/readiness",
        "/api/v1/townlight_access/integration-contracts",
    ):
        limited = client.get(path)
        assert limited.status_code == 429, path
        assert int(limited.headers["retry-after"]) >= 1
        assert limited.json()["error"]["code"] == "public_rate_limited"
    for path, payload in PUBLIC_POST_ROUTES.items():
        limited_post = client.post(path, json=payload)
        assert limited_post.status_code == 429, path
        assert int(limited_post.headers["retry-after"]) >= 1
        assert limited_post.json()["error"]["code"] == "public_rate_limited"

    # Staff and persistence routes are not subject to the public bucket.
    staff_page = client.get("/townlight_access/staff")
    assert staff_page.status_code == 200
    reviews = client.get("/api/v1/townlight_access/reviews", headers=OPERATOR_HEADERS)
    assert reviews.status_code == 200

    # A different client address gets its own bucket.
    other = _client("198.51.100.29")
    assert other.get("/").status_code == 200
    other_limited = other.get("/")
    assert other_limited.status_code == 429
    assert other_limited.json()["error"]["code"] == "public_rate_limited"


def test_delegated_mcp_lifecycle_audit_and_revocation() -> None:
    operator_client = _operator_client()
    minted = operator_client.post(
        "/api/v1/agent/tokens",
        headers=OPERATOR_HEADERS,
        json={"name": "access-test-agent", "scopes": ["read"]},
    )
    assert minted.status_code == 201, minted.text
    token = minted.json()["bearer_token"]
    token_id = minted.json()["token"]["id"]
    agent_headers = {"Authorization": f"Bearer {token}"}
    agent_client = _client("198.51.100.24")

    disabled = agent_client.post(
        "/api/v1/agent/mcp",
        headers=agent_headers,
        json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
    )
    assert disabled.status_code == 403
    assert disabled.json()["error"]["code"] == "delegated_agents_disabled"

    enabled = operator_client.put(
        "/api/v1/agent/policy",
        headers=OPERATOR_HEADERS,
        json={"delegated_agents_enabled": True},
    )
    assert enabled.status_code == 200

    init = agent_client.post(
        "/api/v1/agent/mcp",
        headers=agent_headers,
        json={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
    )
    assert init.status_code == 200
    assert init.json()["result"]["serverInfo"]["name"] == "Townlight Access"

    notified = agent_client.post(
        "/api/v1/agent/mcp",
        headers=agent_headers,
        json={"jsonrpc": "2.0", "method": "notifications/initialized"},
    )
    assert notified.status_code == 202

    tools = agent_client.post(
        "/api/v1/agent/mcp",
        headers=agent_headers,
        json={"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    )
    tool_names = {tool["name"] for tool in tools.json()["result"]["tools"]}
    assert tool_names == {"access_health"}

    call_health = agent_client.post(
        "/api/v1/agent/mcp",
        headers=agent_headers,
        json={
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "access_health", "arguments": {}},
        },
    )
    assert call_health.status_code == 200
    health_payload = json.loads(call_health.json()["result"]["content"][0]["text"])
    assert health_payload["status"] == "ok"
    assert health_payload["version"] == __version__
    assert health_payload["townlight_core"] == CORE_VERSION

    for _ in range(5):
        ping = agent_client.post(
            "/api/v1/agent/mcp",
            headers=agent_headers,
            json={"jsonrpc": "2.0", "id": 5, "method": "ping"},
        )
        assert ping.status_code == 200

    audit = operator_client.get("/api/v1/agent/audit", headers=OPERATOR_HEADERS)
    assert audit.status_code == 200
    audit_payload = audit.json()
    assert audit_payload["ping_count"] >= 5
    entries = audit_payload["entries"]
    assert any(entry["path_or_tool"] == "mcp:tool:access_health" for entry in entries)
    for entry in entries:
        assert {"token_id", "token_name", "method", "path_or_tool", "outcome", "status_code"} <= set(
            entry
        )

    tokens = operator_client.get("/api/v1/agent/tokens", headers=OPERATOR_HEADERS)
    assert tokens.status_code == 200
    assert token not in tokens.text

    revoked = operator_client.delete(
        f"/api/v1/agent/tokens/{token_id}",
        headers=OPERATOR_HEADERS,
    )
    assert revoked.status_code == 200
    after_revoke = agent_client.post(
        "/api/v1/agent/mcp",
        headers=agent_headers,
        json={"jsonrpc": "2.0", "id": 6, "method": "tools/list"},
    )
    assert after_revoke.status_code == 401
    assert after_revoke.json()["error"]["code"] == "agent_token_revoked"


def test_human_only_gate_blocks_agent_tokens_on_staff_and_control_routes() -> None:
    operator_client = _operator_client()
    minted = operator_client.post(
        "/api/v1/agent/tokens",
        headers=OPERATOR_HEADERS,
        json={"name": "human-gate-agent", "scopes": ["read"]},
    )
    assert minted.status_code == 201
    agent_headers = {"Authorization": f"Bearer {minted.json()['bearer_token']}"}
    agent_client = _client("198.51.100.25")

    for method, path in (
        ("GET", "/townlight_access/staff"),
        ("POST", "/api/v1/townlight_access/review"),
        ("GET", "/api/v1/townlight_access/reviews"),
        ("GET", "/api/v1/townlight_access/reviews/r-001"),
        ("POST", "/api/v1/townlight_access/reviews/r-001/records-export"),
        ("GET", "/api/v1/agent/policy"),
        ("PUT", "/api/v1/agent/policy"),
        ("GET", "/api/v1/agent/tokens"),
        ("POST", "/api/v1/agent/tokens"),
        ("DELETE", "/api/v1/agent/tokens/tok-001"),
        ("GET", "/api/v1/agent/audit"),
        ("GET", "/openapi.json"),
        ("GET", "/docs"),
        ("GET", "/redoc"),
    ):
        response = agent_client.request(
            method,
            path,
            headers=agent_headers,
            json=REVIEW_PAYLOAD if method == "POST" else ({} if method == "PUT" else None),
        )
        assert response.status_code == 403, f"{method} {path} returned {response.status_code}"
        assert response.json()["detail"] == "This operation requires a human operator session."

    # Discovery and public routes remain reachable with an agent Bearer token.
    for path in (
        "/health",
        "/robots.txt",
        "/llms.txt",
        "/api/v1/public/openapi.json",
        "/",
        "/ready",
        "/api/v1/townlight_access/readiness",
        "/api/v1/townlight_access/integration-contracts",
        "/townlight_access",
    ):
        assert agent_client.get(path, headers=agent_headers).status_code == 200, path
    analyzed = agent_client.post(
        "/api/v1/townlight_access/analyze",
        headers=agent_headers,
        json=REVIEW_PAYLOAD,
    )
    assert analyzed.status_code == 200


def test_operator_requires_human_write_token_session_in_default_mode() -> None:
    client = _client("198.51.100.26")
    response = client.get("/api/v1/agent/policy")
    assert response.status_code == 403

    non_ascii = client.put(
        "/api/v1/agent/policy",
        headers={b"X-Townlight-Access-Write-Token": "wéird-token".encode()},
        json={"public_agents_enabled": True},
    )
    assert non_ascii.status_code == 403

    app.dependency_overrides[require_agent_operator] = lambda: "access-write-token"
    try:
        allowed = client.get("/api/v1/agent/policy")
        assert allowed.status_code == 200
        assert allowed.json()["public_agents_enabled"] is True
    finally:
        app.dependency_overrides.pop(require_agent_operator, None)


def test_env_policy_typo_fails_closed_and_sidecar_precedence(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    policy = load_policy_from_env("TOWNLIGHT_ACCESS")
    assert policy.public_agents_enabled is True
    assert policy.ai_training_allowed is False
    assert policy.delegated_agents_enabled is False
    assert policy.rate_limit_per_minute == 60

    monkeypatch.setenv("TOWNLIGHT_ACCESS_PUBLIC_AGENTS_ENABLED", "tru")
    typo_policy = load_policy_from_env("TOWNLIGHT_ACCESS")
    assert typo_policy.public_agents_enabled is False

    override = tmp_path / "override.json"
    monkeypatch.setenv("TOWNLIGHT_ACCESS_AGENT_ACCESS_PATH", str(override))
    assert resolve_agent_access_path() == override

    monkeypatch.delenv("TOWNLIGHT_ACCESS_AGENT_ACCESS_PATH")
    profile_root = tmp_path / "profile"
    monkeypatch.setenv("TOWNLIGHT_PROFILE_ROOT", str(profile_root))
    assert resolve_agent_access_path() == profile_root / "agent-access" / "townlight-access.json"

    monkeypatch.delenv("TOWNLIGHT_PROFILE_ROOT")
    monkeypatch.setenv("TOWNLIGHT_ACCESS_TESTING", "1")
    testing_path = resolve_agent_access_path()
    assert testing_path.parent.name == "townlight-agent-access"
    assert testing_path.name.startswith("townlight-access-")

    monkeypatch.delenv("TOWNLIGHT_ACCESS_TESTING")
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    if os.name == "nt":
        assert resolve_agent_access_path().name == "townlight-access.json"


def test_mount_uses_townlight_access_env_prefix_for_default_policy(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    assert ENV_PREFIX == "TOWNLIGHT_ACCESS"
    monkeypatch.setenv("TOWNLIGHT_ACCESS_AGENT_ACCESS_PATH", str(tmp_path / "agent-access.json"))
    monkeypatch.setenv("TOWNLIGHT_ACCESS_PUBLIC_AGENTS_ENABLED", "false")
    monkeypatch.setenv("TOWNLIGHT_ACCESS_AI_TRAINING_ALLOWED", "true")
    monkeypatch.setenv("TOWNLIGHT_ACCESS_DELEGATED_AGENTS_ENABLED", "true")
    monkeypatch.setenv("TOWNLIGHT_ACCESS_AGENT_RATE_LIMIT_PER_MINUTE", "17")

    fresh_app = FastAPI()
    store = mount_access_agent_ready(fresh_app)
    policy = store.policy()
    assert policy.public_agents_enabled is False
    assert policy.ai_training_allowed is True
    assert policy.delegated_agents_enabled is True
    assert policy.rate_limit_per_minute == 17

    # A different prefix must not pick up TOWNLIGHT_ACCESS_* values.
    other = load_policy_from_env("OTHER_MODULE")
    assert other.public_agents_enabled is True
    assert other.ai_training_allowed is False
    assert other.delegated_agents_enabled is False
    assert other.rate_limit_per_minute == 60


def test_root_path_prefix_enforces_public_policy_and_mcp() -> None:
    operator_client = _operator_client()
    minted = operator_client.post(
        "/api/v1/agent/tokens",
        headers=OPERATOR_HEADERS,
        json={"name": "root-path-agent", "scopes": ["read"]},
    )
    assert minted.status_code == 201, minted.text
    token = minted.json()["bearer_token"]
    enabled = operator_client.put(
        "/api/v1/agent/policy",
        headers=OPERATOR_HEADERS,
        json={"delegated_agents_enabled": True, "public_agents_enabled": False},
    )
    assert enabled.status_code == 200

    prefixed = TestClient(app, client=("198.51.100.30", 50000), root_path="/access")
    off_page = prefixed.get("/access/townlight_access")
    assert off_page.status_code == 403
    assert off_page.json()["error"]["code"] == "public_agents_disabled"

    mcp = prefixed.post(
        "/access/api/v1/agent/mcp",
        headers={"Authorization": f"Bearer {token}"},
        json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
    )
    assert mcp.status_code == 200, mcp.text
    assert {tool["name"] for tool in mcp.json()["result"]["tools"]} == {"access_health"}


def test_trusted_proxy_isolates_resident_public_rate_limit_buckets() -> None:
    from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

    operator_client = _operator_client()
    policy = operator_client.put(
        "/api/v1/agent/policy",
        headers=OPERATOR_HEADERS,
        json={"rate_limit_per_minute": 1},
    )
    assert policy.status_code == 200

    proxied = ProxyHeadersMiddleware(app, trusted_hosts=["172.30.0.1"])
    gateway_client = TestClient(proxied, client=("172.30.0.1", 50000))
    resident_a = gateway_client.get(
        "/townlight_access",
        headers={"X-Forwarded-For": "203.0.113.10"},
    )
    assert resident_a.status_code == 200
    resident_b = gateway_client.get(
        "/townlight_access",
        headers={"X-Forwarded-For": "203.0.113.11"},
    )
    assert resident_b.status_code == 200
    resident_a_again = gateway_client.get(
        "/townlight_access",
        headers={"X-Forwarded-For": "203.0.113.10"},
    )
    assert resident_a_again.status_code == 429
    assert resident_a_again.json()["error"]["code"] == "public_rate_limited"

    # An untrusted peer cannot rotate X-Forwarded-For to get fresh buckets.
    untrusted = TestClient(proxied, client=("198.51.100.40", 50000))
    first = untrusted.get(
        "/townlight_access",
        headers={"X-Forwarded-For": "203.0.113.20"},
    )
    assert first.status_code == 200
    second = untrusted.get(
        "/townlight_access",
        headers={"X-Forwarded-For": "203.0.113.21"},
    )
    assert second.status_code == 429
    assert second.json()["error"]["code"] == "public_rate_limited"


def test_non_ascii_write_token_succeeds_when_sent_as_utf8(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN", "tök-token")
    client = _client("198.51.100.27")
    ok = client.get(
        "/api/v1/townlight_access/reviews",
        headers={b"X-Townlight-Access-Write-Token": "tök-token".encode()},
    )
    assert ok.status_code == 200, ok.text
    wrong = client.get(
        "/api/v1/townlight_access/reviews",
        headers={b"X-Townlight-Access-Write-Token": "tök-token-x".encode()},
    )
    assert wrong.status_code == 403


HEADER = "X-Townlight-Access-Write-Token"


def test_latin1_decoded_header_form_is_accepted_and_wrong_tokens_are_not() -> None:
    """A browser fetch latin-1-encodes a non-ASCII header value; Starlette decodes as latin-1.

    The UTF-8 bytes of the token therefore reach the server re-decoded as latin-1, so the
    server sees a mangled string rather than the configured token. Comparing that string
    against the configured token used to reject every non-ASCII token as wrong.

    Note the consequence for the staff page: a token holding characters outside latin-1
    cannot be put on the wire by `fetch` at all, so such a token must be configured in
    latin-1 or the page cannot use it.
    """

    configured = "tök-token"
    wire = configured.encode("utf-8")
    decoded = wire.decode("latin-1")

    # The mangled form Starlette hands the guard, and the raw form a script sends.
    assert _token_matches(decoded, configured) is True
    assert _token_matches(wire.decode("utf-8"), configured) is True

    # A near-miss, an empty value and None must all still be refused.
    assert _token_matches(decoded + "x", configured) is False
    assert _token_matches("", configured) is False
    assert _token_matches("tök", configured) is False

    # End to end on the real wire: the bytes a browser puts on the socket.
    client = _client("198.51.100.61")
    with _trusted_token(configured):
        accepted = client.get(
            "/api/v1/townlight_access/reviews",
            headers=[(HEADER.encode(), wire)],
        )
        assert accepted.status_code == 200, accepted.text
        refused = client.get(
            "/api/v1/townlight_access/reviews",
            headers=[(HEADER.encode(), wire + b"x")],
        )
        assert refused.status_code == 403
        blank = client.get("/api/v1/townlight_access/reviews", headers=[(HEADER.encode(), b"")])
        assert blank.status_code == 403


def test_non_latin1_token_does_not_admit_its_surviving_fragment() -> None:
    """A token with characters outside latin-1 must not be matched by a fragment of itself.

    Building the latin-1 candidate form with `errors="ignore"` silently dropped every
    character outside latin-1, so the configured token `пароль1` also accepted the bare
    header `1` - an authentication bypass on every guarded persistence route. The latin-1
    form is now skipped when it cannot be encoded, leaving the UTF-8 bytes as the only
    accepted wire form for such a token.
    """

    for configured, fragment in (
        ("пароль1", "1"),
        ("日本語の長い秘密トークン2027", "2027"),
    ):
        # The unit-level claim: the fragment is not one of the accepted forms.
        assert _token_matches(fragment, configured) is False
        assert _token_matches(configured, configured) is True

        # On the real wire, for a read route and for a write route.
        client = _client("198.51.100.63")
        with _trusted_token(configured):
            wire = configured.encode("utf-8")
            accepted = client.get(
                "/api/v1/townlight_access/reviews",
                headers=[(HEADER.encode(), wire)],
            )
            assert accepted.status_code == 200, accepted.text

            refused = client.get(
                "/api/v1/townlight_access/reviews",
                headers=[(HEADER.encode(), fragment.encode("utf-8"))],
            )
            assert refused.status_code == 403, refused.text

            written = client.post(
                "/api/v1/townlight_access/review",
                headers={HEADER: fragment},
                json=REVIEW_PAYLOAD,
            )
            assert written.status_code == 403, written.text


def _latin1_replacement_form(configured: str) -> str:
    """The header value a client would send if the latin-1 form used `errors="replace"`.

    `errors="ignore"` was the round 2 bug: it dropped every character outside latin-1
    and left a surviving fragment as an accepted token. `errors="replace"` is the next
    wrong turn, and it is worse to miss because it does not weaken the token to a
    fragment - it replaces it with a fixed, guessable string of question marks.
    """

    return configured.encode("latin-1", errors="replace").decode("latin-1")


def test_replacement_character_form_is_not_an_accepted_token() -> None:
    """The latin-1 candidate form must be skipped, never filled with replacement bytes.

    A token holding characters outside latin-1 has exactly one accepted wire form: its
    UTF-8 bytes. Building the latin-1 candidate with `errors="replace"` instead of
    letting it raise would add a second accepted form made entirely of question marks,
    so `??????1` would open every guarded persistence route against a configured
    `пароль1`. That change passes every other test in this file, so it needs its own.
    """

    for configured in ("пароль1", "日本語の長い秘密トークン2027"):
        replacement_form = _latin1_replacement_form(configured)
        assert replacement_form != configured
        assert set(replacement_form) >= {"?"}, replacement_form

        # The unit-level claim: the replacement form is not one of the accepted forms,
        # while the configured token still is.
        assert _token_matches(replacement_form, configured) is False
        assert _token_matches(configured, configured) is True

        # On the real wire, for a read route and for a write route.
        client = _client("198.51.100.99")
        with _trusted_token(configured):
            refused = client.get(
                "/api/v1/townlight_access/reviews",
                headers={HEADER: replacement_form},
            )
            assert refused.status_code == 403, refused.text

            written = client.post(
                "/api/v1/townlight_access/review",
                headers={HEADER: replacement_form},
                json=REVIEW_PAYLOAD,
            )
            assert written.status_code == 403, written.text

            accepted = client.get(
                "/api/v1/townlight_access/reviews",
                # Raw bytes: httpx refuses a non-latin-1 header value, and sending the
                # UTF-8 octets directly is exactly what a non-browser client does.
                headers=[(HEADER.encode(), configured.encode("utf-8"))],
            )
            assert accepted.status_code == 200, accepted.text


def test_unconfigured_write_token_fails_closed_on_every_persistence_route(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An unset or empty token must 503 every persistence route, reads included."""

    client = _client("198.51.100.62")
    saved = client.post(
        "/api/v1/townlight_access/review",
        headers=OPERATOR_HEADERS,
        json=REVIEW_PAYLOAD,
    )
    assert saved.status_code == 200, saved.text
    review_id = saved.json()["review_id"]

    for unset in ("delete", "empty"):
        if unset == "delete":
            monkeypatch.delenv("TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN", raising=False)
        else:
            monkeypatch.setenv("TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN", "")

        probes = (
            ("post", "/api/v1/townlight_access/review", REVIEW_PAYLOAD, None),
            ("get", "/api/v1/townlight_access/reviews", None, None),
            ("get", f"/api/v1/townlight_access/reviews/{review_id}", None, None),
            (
                "post",
                f"/api/v1/townlight_access/reviews/{review_id}/records-export",
                None,
                None,
            ),
        )
        for method, path, payload, headers in probes:
            response = (
                client.post(path, json=payload, headers=headers)
                if method == "post"
                else client.get(path, headers=headers)
            )
            assert response.status_code == 503, (unset, path, response.status_code, response.text)
            detail = response.json()["detail"]
            assert "TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN" in detail["fix"], (unset, path, detail)

        # The operator routes fail closed the same way.
        operator = client.put(
            "/api/v1/agent/policy",
            headers=OPERATOR_HEADERS,
            json={"public_agents_enabled": True},
        )
        assert operator.status_code == 503, (unset, operator.text)

        monkeypatch.setenv("TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN", "test-write-token")


class _UvicornRootPath:
    """Simulate uvicorn setting scope['path'] = root_path + request path."""

    def __init__(self, target_app: Any, root_path: str) -> None:
        self.app = target_app
        self.root_path = root_path

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        if scope["type"] == "http":
            scope = dict(scope)
            scope["root_path"] = self.root_path
            scope["path"] = self.root_path + scope["path"]
        await self.app(scope, receive, send)


def test_trailing_newline_path_cannot_bypass_public_policy_or_rate_limit() -> None:
    operator_client = _operator_client()
    off = operator_client.put(
        "/api/v1/agent/policy",
        headers=OPERATOR_HEADERS,
        json={"public_agents_enabled": False},
    )
    assert off.status_code == 200

    client = _client("198.51.100.41")
    for path in (
        "/townlight_access%0A",
        "/llms.txt%0A",
        "/api/v1/public/openapi.json%0A",
    ):
        response = client.get(path)
        assert response.status_code == 403, path
        assert response.json()["error"]["code"] == "public_agents_disabled"
    for path, payload in PUBLIC_POST_ROUTES.items():
        response = client.post(path + "%0A", json=payload)
        assert response.status_code == 403, path
        assert response.json()["error"]["code"] == "public_agents_disabled"

    enabled = operator_client.put(
        "/api/v1/agent/policy",
        headers=OPERATOR_HEADERS,
        json={"public_agents_enabled": True, "rate_limit_per_minute": 1},
    )
    assert enabled.status_code == 200
    app.state.public_rate_limiter.reset()

    limited_client = _client("198.51.100.42")
    first = limited_client.post(
        "/api/v1/townlight_access/analyze%0A",
        json=PUBLIC_POST_ROUTES["/api/v1/townlight_access/analyze"],
    )
    assert first.status_code != 429, first.text
    for _ in range(2):
        limited = limited_client.post(
            "/api/v1/townlight_access/analyze%0A",
            json=PUBLIC_POST_ROUTES["/api/v1/townlight_access/analyze"],
        )
        assert limited.status_code == 429, limited.text
        assert limited.json()["error"]["code"] == "public_rate_limited"

    other = _client("198.51.100.43")
    first_page = other.get("/townlight_access%0A")
    assert first_page.status_code in {200, 404}, first_page.text
    second_page = other.get("/townlight_access%0A")
    assert second_page.status_code == 429
    assert second_page.json()["error"]["code"] == "public_rate_limited"


def test_trailing_slash_root_path_enforces_public_policy_rate_limit_and_mcp() -> None:
    operator_client = _operator_client()
    minted = operator_client.post(
        "/api/v1/agent/tokens",
        headers=OPERATOR_HEADERS,
        json={"name": "trailing-slash-root-agent", "scopes": ["read"]},
    )
    assert minted.status_code == 201, minted.text
    token = minted.json()["bearer_token"]
    off = operator_client.put(
        "/api/v1/agent/policy",
        headers=OPERATOR_HEADERS,
        json={"delegated_agents_enabled": True, "public_agents_enabled": False},
    )
    assert off.status_code == 200

    prefixed = TestClient(app, client=("198.51.100.31", 50000), root_path="/access/")
    for path in (
        "/access//townlight_access",
        "/access//llms.txt",
        "/access//api/v1/public/openapi.json",
    ):
        response = prefixed.get(path)
        assert response.status_code == 403, (path, response.text)
        assert response.json()["error"]["code"] == "public_agents_disabled"
    for path, payload in PUBLIC_POST_ROUTES.items():
        response = prefixed.post("/access/" + path, json=payload)
        assert response.status_code == 403, (path, response.text)
        assert response.json()["error"]["code"] == "public_agents_disabled"

    mcp = prefixed.post(
        "/access//api/v1/agent/mcp",
        headers={"Authorization": f"Bearer {token}"},
        json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
    )
    assert mcp.status_code == 200, mcp.text
    assert {tool["name"] for tool in mcp.json()["result"]["tools"]} == {"access_health"}

    enabled = operator_client.put(
        "/api/v1/agent/policy",
        headers=OPERATOR_HEADERS,
        json={"public_agents_enabled": True, "rate_limit_per_minute": 1},
    )
    assert enabled.status_code == 200
    app.state.public_rate_limiter.reset()
    limited = TestClient(app, client=("198.51.100.32", 50000), root_path="/access/")
    first = limited.post(
        "/access//api/v1/townlight_access/analyze",
        json=PUBLIC_POST_ROUTES["/api/v1/townlight_access/analyze"],
    )
    assert first.status_code != 429, first.text
    for _ in range(2):
        blocked = limited.post(
            "/access//api/v1/townlight_access/analyze",
            json=PUBLIC_POST_ROUTES["/api/v1/townlight_access/analyze"],
        )
        assert blocked.status_code == 429, blocked.text
        assert blocked.json()["error"]["code"] == "public_rate_limited"


def test_odd_root_path_values_enforce_public_policy_and_rate_limit() -> None:
    operator_client = _operator_client()
    off = operator_client.put(
        "/api/v1/agent/policy",
        headers=OPERATOR_HEADERS,
        json={"public_agents_enabled": False},
    )
    assert off.status_code == 200

    for index, root_path in enumerate(("access", "access/", "//access")):
        wrapped = _UvicornRootPath(app, root_path)
        client = TestClient(wrapped, client=(f"198.51.100.{60 + index}", 50000))
        for path in ("/", "/townlight_access", "/llms.txt", "/api/v1/public/openapi.json"):
            response = client.get(path)
            assert response.status_code == 403, (root_path, path, response.text)
            assert response.json()["error"]["code"] == "public_agents_disabled"
        post_response = client.post(
            "/api/v1/townlight_access/analyze",
            json=PUBLIC_POST_ROUTES["/api/v1/townlight_access/analyze"],
        )
        assert post_response.status_code == 403, (root_path, post_response.text)
        assert post_response.json()["error"]["code"] == "public_agents_disabled"

    enabled = operator_client.put(
        "/api/v1/agent/policy",
        headers=OPERATOR_HEADERS,
        json={"public_agents_enabled": True, "rate_limit_per_minute": 1},
    )
    assert enabled.status_code == 200
    for index, root_path in enumerate(("access", "access/", "//access")):
        app.state.public_rate_limiter.reset()
        wrapped = _UvicornRootPath(app, root_path)
        client = TestClient(wrapped, client=(f"198.51.100.{70 + index}", 50000))
        first = client.get("/townlight_access")
        assert first.status_code == 200, (root_path, first.text)
        second = client.get("/townlight_access")
        assert second.status_code == 429, (root_path, second.text)
        assert second.json()["error"]["code"] == "public_rate_limited"
