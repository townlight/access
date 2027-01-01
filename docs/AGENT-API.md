# Townlight Access Agent API & Discovery Guide

Townlight Access implements the [ForkCommons Agent-Ready Standard v1.0](https://github.com/forkcommons/.github/blob/main/docs/AGENT-READY-STANDARD.md).

- **Tagged Windows release `townlight-windows-v1.13.0.3` (`1.13.0.3`):** Level 1. `install-manifest.json` describes the signed `Townlight-Windows-x64-1.13.0.3.msi`, its `SHA256SUMS-Windows-1.13.0.3.txt`, silent installation, headless bootstrap, and the `/health` probe. The Windows 1.13.0.3 MSI ships Townlight Access 0.5.0 with Townlight Core 1.3.0.dev4.
- **Unreleased `main` (Townlight Access 0.5.0 + Townlight Core 1.3.0.dev6):** Level 3. Adds runtime discovery endpoints (`/robots.txt`, `/llms.txt`, `/api/v1/public/openapi.json`), operator-managed public-agent policy and rate limits, scoped delegated Bearer tokens, the `POST /api/v1/agent/mcp` JSON-RPC endpoint, and the persisted agent audit log.

> **Operator control surface status on unreleased `main`:** The Level 3 operator controls are exposed as authenticated operator API routes (`/api/v1/agent/policy`, `/api/v1/agent/tokens`, `DELETE /api/v1/agent/tokens/{id}`, `/api/v1/agent/audit`) secured by the existing human write-token header (`X-Townlight-Access-Write-Token: <configured secret>`, set via `TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN`; missing/invalid returns `403`, unconfigured returns `503`). The write token proves possession of the shared token; it does not establish an individual staff identity. A dedicated Agent Access UI panel or CLI command is pending; the API routes are the complete control surface today.

## Default Operator Policy

| Control | Default | Environment Variable | Invalid/Typo Behavior |
| :--- | :--- | :--- | :--- |
| Public live-agent read access (`ai-input`) | **ON** (`true`) | `TOWNLIGHT_ACCESS_PUBLIC_AGENTS_ENABLED` | Fails closed to `false` (warning logged) |
| AI model training crawlers (`ai-train`) | **OFF** (`false`) | `TOWNLIGHT_ACCESS_AI_TRAINING_ALLOWED` | Fails closed to `false` (warning logged) |
| Delegated operator agents (Bearer + MCP) | **OFF** (`false`) | `TOWNLIGHT_ACCESS_DELEGATED_AGENTS_ENABLED` | Fails closed to `false` (warning logged) |
| Public/MCP rate limit (per client IP or token/min) | `60` (`1..=600`) | `TOWNLIGHT_ACCESS_AGENT_RATE_LIMIT_PER_MINUTE` | Falls back to `60` (warning logged) |
| Agent Access sidecar path | Platform default (see below) | `TOWNLIGHT_ACCESS_AGENT_ACCESS_PATH` | Overrides profile/testing defaults |

The sidecar path resolves in this order: `TOWNLIGHT_ACCESS_AGENT_ACCESS_PATH`, `TOWNLIGHT_PROFILE_ROOT/agent-access/townlight-access.json`, a per-process temporary file when `TOWNLIGHT_ACCESS_TESTING=1`, `%LOCALAPPDATA%\CivicSuite\agent-access\townlight-access.json` on Windows, and `~/.local/state/townlight/agent-access/townlight-access.json` on Linux/macOS. The directory that holds the sidecar must be writable by the service account; if the sidecar file cannot be created, the application fails to start. A corrupt sidecar is quarantined (`*.corrupt.<timestamp>`) and fails closed (`public_agents_enabled=false`, `delegated_agents_enabled=false`, `ai_training_allowed=false`).

## Runtime Discovery Endpoints (unreleased `main`)

| Method & Path | Purpose |
| :--- | :--- |
| `GET /health` | JSON liveness probe (`{"status":"ok","service":"townlight_access","version":"0.5.0","townlight_core_version":"1.3.0.dev6"}`); always available |
| `GET /robots.txt` | Crawler rules with `Content-Signal` matching active policy and `Allow` before `Disallow`; always available |
| `GET /llms.txt` | Plain-Markdown overview, public routes, operator controls, and human-only gates (`403 public_agents_disabled` when off) |
| `GET /api/v1/public/openapi.json` | Filtered OpenAPI 3.1 schema containing only public GET routes, with security schemes and requirements stripped (`403` when off) |

## Public Routes (enforced by public-agent policy and rate limit)

| Method & Path | Purpose |
| :--- | :--- |
| `GET /health` | Dependency/version health JSON (exempt from the public rate limit and OFF switch) |
| `GET /` | Module status and boundaries |
| `GET /ready` | Public-use readiness for local review-record persistence |
| `GET /api/v1/townlight_access/readiness` | Detailed local persistence readiness |
| `GET /api/v1/townlight_access/integration-contracts` | Published integration contracts |
| `GET /townlight_access` | Public accessibility checker (UI) |
| `POST /api/v1/townlight_access/analyze` | Stateless accessibility analysis (public compute route; excluded from the public OpenAPI schema because it is POST-only) |
| `POST /api/v1/townlight_access/plain-language` | Deterministic plain-language rewrite (public compute route; excluded from the public OpenAPI schema because it is POST-only) |
| `POST /api/v1/townlight_access/language-variant` | Multilingual draft variant, human-review flagged (public compute route; excluded from the public OpenAPI schema because it is POST-only) |
| `POST /api/v1/townlight_access/forms` | Accessible form publication checks (public compute route; excluded from the public OpenAPI schema because it is POST-only) |
| `POST /api/v1/townlight_access/publishing-workflow` | Staff publication workflow steps/blockers (public compute route; excluded from the public OpenAPI schema because it is POST-only) |
| `POST /api/v1/townlight_access/ada-title-ii` | ADA Title II review-support checklist (public compute route; excluded from the public OpenAPI schema because it is POST-only) |
| `POST /api/v1/townlight_access/tagged-pdf` | Tagged-PDF heading expectations (public compute route; excluded from the public OpenAPI schema because it is POST-only) |
| `POST /api/v1/townlight_access/export` | Records-ready export checklist, stateless (public compute route; excluded from the public OpenAPI schema because it is POST-only) |

The public OpenAPI schema at `/api/v1/public/openapi.json` contains only the GET public routes (`/health`, `/`, `/ready`, `/api/v1/townlight_access/readiness`, `/api/v1/townlight_access/integration-contracts`, `/townlight_access`); the POST-only public helper routes are documented here and in `/llms.txt` instead.

The staff workspace and persistence routes (`/townlight_access/staff`, `POST /api/v1/townlight_access/review`, `GET /api/v1/townlight_access/reviews`, `GET /api/v1/townlight_access/reviews/{review_id}`, `POST /api/v1/townlight_access/reviews/{review_id}/records-export`) are excluded from the public OpenAPI schema, the public routes list in `/llms.txt`, `/robots.txt` allow rules, public-agent OFF switch, and public rate limit. They are blocked for delegated agent Bearer tokens by the human-only gate. All four persistence routes (`POST /api/v1/townlight_access/review`, `GET /api/v1/townlight_access/reviews`, `GET /api/v1/townlight_access/reviews/{review_id}`, `POST /api/v1/townlight_access/reviews/{review_id}/records-export`) require the `X-Townlight-Access-Write-Token` header for human operators; callers without a valid token receive `403` on both reads and writes, even when public agent access is off. The token is compared against both the UTF-8 and the latin-1 byte forms of the configured token, so non-ASCII tokens sent as UTF-8 are supported. A token containing characters outside latin-1 has only its UTF-8 form on the wire, which a browser cannot produce.

All public routes and discovery share one per-client sliding-window rate limit (`TOWNLIGHT_ACCESS_AGENT_RATE_LIMIT_PER_MINUTE`, default `60` per minute) across `/llms.txt`, `/api/v1/public/openapi.json`, `/`, `/ready`, `/api/v1/townlight_access/readiness`, `/api/v1/townlight_access/integration-contracts`, `/townlight_access`, and the public accessibility helper POST routes. Exceeding it returns HTTP `429 Too Many Requests` with a `Retry-After` header and `{"error":{"code":"public_rate_limited",...}}`. `/health` and `/robots.txt` are exempt from the public rate limit.

Turning public agent access off (`public_agents_enabled=false`) returns HTTP `403` with `{"error":{"code":"public_agents_disabled",...}}` on `/`, `/ready`, `/api/v1/townlight_access/readiness`, `/api/v1/townlight_access/integration-contracts`, `/townlight_access`, the public accessibility helper POST routes, `/llms.txt`, and `/api/v1/public/openapi.json`. Because those are shared public routes, this also blocks human visitors on them until public access is turned back on; `/health`, `/robots.txt`, the staff workspace, and the persistence routes remain available (the persistence routes still require the write token).

## Level 3 Delegated Agent Access (Operator-Controlled, Default Off)

1. An authenticated human operator enables delegated access with `PUT /api/v1/agent/policy` (`{"delegated_agents_enabled": true}`).
2. The operator mints a scoped token with `POST /api/v1/agent/tokens` (`{"name": "...", "scopes": ["read"]}`, optional `ttl_seconds`). The plaintext `tl_agent_<id>.<secret>` token is returned once; only its SHA-256 hash is persisted.
3. The agent calls `POST /api/v1/agent/mcp` with `Authorization: Bearer tl_agent_...` using JSON-RPC 2.0 (`initialize`, `notifications/initialized`, `ping`, `tools/list`, `tools/call`).

Available MCP tools (all require the `read` scope):

| Tool | Description |
| :--- | :--- |
| `access_health` | Return Townlight Access health status and version. |

Every authenticated MCP call is recorded in the bounded persisted audit log (`GET /api/v1/agent/audit`) with `token_id`, `token_name`, `method`, `path_or_tool`, `outcome`, and `status_code`. `ping` calls update in-memory counters only and never evict tool-read audit entries. Revoking a token with `DELETE /api/v1/agent/tokens/{id}` immediately rejects further calls with `401 agent_token_revoked`.

## Human-Only Gates

The following routes are blocked for delegated `tl_agent_...` Bearer tokens with `403` (`This operation requires a human operator session.`), even when delegated access is enabled:

- Staff workspace and persisted accessibility review routes (`/townlight_access/staff`, `POST /api/v1/townlight_access/review`, `GET /api/v1/townlight_access/reviews`, `GET /api/v1/townlight_access/reviews/{review_id}`, `POST /api/v1/townlight_access/reviews/{review_id}/records-export`)
- Agent Access policy, token, and audit administration (`/api/v1/agent/policy`, `/api/v1/agent/tokens`, `/api/v1/agent/audit`)
- API docs (`/openapi.json`, `/docs`, `/redoc`); agent tokens blocked

The write token (`X-Townlight-Access-Write-Token`) guards all four persistence routes (`POST /api/v1/townlight_access/review`, `GET /api/v1/townlight_access/reviews`, `GET /api/v1/townlight_access/reviews/{review_id}`, `POST /api/v1/townlight_access/reviews/{review_id}/records-export`) and the Agent Access operator routes, on reads and writes alike. Callers without a valid token receive `403`, even when public agent access is off; if the token is unset or empty the guard fails closed and every persistence route returns `503`.

Discovery/health paths (`/health`, `/robots.txt`, `/llms.txt`, `/api/v1/public/openapi.json`), public routes (`/`, `/ready`, `/api/v1/townlight_access/readiness`, `/api/v1/townlight_access/integration-contracts`, `/townlight_access`, and the public accessibility helper POST routes), and the MCP endpoint `/api/v1/agent/mcp` remain reachable with an agent Bearer token.

## Verifying Locally

```bash
python <forkcommons-.github>/tools/forkcommons-agent-check/agent_check.py verify-manifest install-manifest.json
python <forkcommons-.github>/tools/forkcommons-agent-check/agent_check.py verify-live http://127.0.0.1:8000 --require-level 2 --public-openapi-path /api/v1/public/openapi.json
```
