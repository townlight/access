Townlight Access, in the Townlight for Windows public beta, helps town staff review publications for accessibility and draft plain-language rewrites and translations, with a record of the check. [A Fork Commons project](https://forkcommons.org/townlight.html#shipping-now).

## Windows 1.13.0.3 current release

Townlight for Windows 1.13.0.3 is the current signed public beta. See the [release notes](https://github.com/townlight/townlight/releases/tag/townlight-windows-v1.13.0.3) and [acceptance record](https://github.com/townlight/townlight/releases/download/townlight-windows-v1.13.0.3/ACCEPTANCE-Windows-1.13.0.3.md).

Townlight for Windows 1.13.0.3 is a feature update. It adds the Request pile and draft answers to Townlight Records on Windows: a clerk can bring in public records requests from email files, lists, or a read-only mailbox, count due dates under the Colorado and Massachusetts records laws, and draft, approve, and send answers one request at a time. It adds released-before copies, a requester's private page for requests sent from the town website, and optional local-AI help to find repeat requests (off until an administrator turns it on). Townlight Safety 0.1.1 is included as an unpublished `inspections-preview` candidate: it stores approved public information, training records, and aggregate statistics, excludes criminal-justice information, and is not police records. The city website gets fixes for Parks, 311, email preferences, meeting captions, and public records requests. Security fixes stop the Resident/Public walk-up screen from showing other people's records requests and clear staff data when switching to Resident/Public. Townlight Core is 1.3.0.dev4, Townlight Records 1.8.3, Townlight Meetings 1.0.9, and Townlight Code 1.0.11. No module version changed from 1.13.0.2.

This module is released as part of the Townlight Windows suite. For the current release, see [Townlight Windows 1.13.0.3](https://github.com/townlight/townlight/releases/tag/townlight-windows-v1.13.0.3).

For an existing city, make and verify a backup, close Townlight, run the signed Windows 1.13.0.3 MSI, then reopen Townlight under the same Windows account and existing profile. Townlight for Windows 1.13.0.3 was tested on the exact signed installer: a fresh installation and an upgrade from 1.13.0.2 passed in strict mode, and uninstall kept every city data file unchanged. These tests use synthetic data and a test portal, not real city data.

## Earlier releases

### Windows 1.9.1.1 historical Station recorder release

Windows 1.9.1.1 improved the clerk workflows for Records, Meetings, and Code, added Open Hall icons, and fixed the ten-second Station preview.

[Release and downloads](https://github.com/townlight/townlight/releases/tag/townlight-windows-v1.9.1.1) · [Acceptance and limits](https://github.com/townlight/townlight/releases/download/townlight-windows-v1.9.1.1/ACCEPTANCE-Windows-1.9.1.1.md).

### Windows 1.7.0.1 historical acceptance

The [Windows 1.7.0.1 acceptance](https://github.com/townlight/townlight/releases/download/townlight-beta-1-windows-1.7.0.1/ACCEPTANCE-Windows-1.7.0.1.md) recorded installed export, restart and recovery results and covered the installed staff workflow.

Townlight for Windows 1.13.0.3 (signed public beta)

Windows 1.8.1.1 added shared meeting imports for 31 source families, with 34 supported source/format pairs. Installed Windows Sandbox checks exercised preview, save and durable readback using public captures and fixtures, plus the documented Townlight handoffs. These checks do not establish automatic discovery on every live portal or a complete retest of every module.

- <a href="https://townlight.github.io/manuals/access.html#townlight-access-user-manual" id="toc-townlight-access-user-manual">Townlight Access User Manual</a>
  - <a href="https://townlight.github.io/manuals/access.html#windows-staff-workflow-0.5.0" id="toc-windows-staff-workflow-0.5.0">Windows staff workflow — 0.5.0</a>
  - <a href="https://townlight.github.io/manuals/access.html#standalone-support-service" id="toc-standalone-support-service">Standalone support service</a>
  - <a href="https://townlight.github.io/manuals/access.html#part-1-for-civic-staff" id="toc-part-1-for-civic-staff">Part 1 — For Civic Staff</a>
  - <a href="https://townlight.github.io/manuals/access.html#part-2-for-it-technical-staff" id="toc-part-2-for-it-technical-staff">Part 2 — For IT &amp; Technical Staff</a>

<span id="townlight_access-user-manual"></span>

# Townlight Access User Manual

## Earlier release: shared meeting imports · Windows 1.8.1.1

Windows 1.8.1.1 added shared meeting imports for 31 source families, with 34 supported source/format pairs. Installed Windows Sandbox checks exercised preview, save and durable readback using public captures and fixtures, plus the documented Townlight handoffs. These checks do not establish automatic discovery on every live portal or a complete retest of every module.

[All 31 sources, formats and handoffs](https://townlight.github.io/manuals/meeting-imports.html) · [Installed acceptance](https://github.com/townlight/townlight/releases/download/townlight-windows-v1.8.1.1/ACCEPTANCE-Windows-1.8.1.1.md).

Windows 1.9.1.1 contained Station 0.4.4, Records 1.8.0.dev4, Townlight Runtime 0.3.3 and Meetings 1.0.6. The release acceptance summary identifies the verified workflows and the builds that produced the evidence.


## Windows staff workflow — 0.5.0

For a new city, install the signed Townlight Windows 1.13.0.3 MSI and complete first-run under the intended named Windows account with an empty database and a new profile. For an existing city, verify the backup, close Townlight, run the signed 1.13.0.3 MSI, and reopen under the same Windows account and profile. Townlight for Windows 1.13.0.3 was tested on the exact signed installer: a fresh installation and an upgrade from 1.13.0.2 passed in strict mode, and uninstall kept every city data file unchanged. These tests use synthetic data and a test portal, not real city data. The approved profile path is `%LOCALAPPDATA%\CivicSuite`. Keep existing profiles and backups.

1.  Sign in with an account allowed to use Access and enable the Access capability. Open Accessibility and enter the actual source title, text, language and image-description information.
2.  Save the review. Reopen it to inspect the source, deterministic findings and any saved local-model advice, model identity and outcome. Advice is not a certified accessibility finding or approval.
3.  For plain-language or translation work, enter the actual source and request a draft. The Windows path uses the suite’s configured local model. Saved drafts retain source/output, language, model/outcome, staff actor/time and the requirement for qualified human review. An unavailable-model sample is labeled as a sample; it is not a translation of the input.
4.  Reopen saved drafts from Access, including after restarting the app. Select Export record on the desired review or draft. The desktop writes a Markdown record and verifies its content hash and companion manifest before reporting completion. The fenced JSON is the complete record, including source, output/advice and relevant provenance; ordinary HTML rendering is unnecessary to read it.
5.  To hand the record to Records, open the intended Records request, attach the actual exported Markdown file using Records’ native file picker, and read it back from that request. A successful Access export alone does not attach evidence to a request or authorize disclosure. Records permissions and review/release rules still apply.

The complete review export includes reviewed source, findings, saved advice/model/outcome where available, actor/time, relevant audit history and advisory limits. Draft exports include the retained source/output pair and review status. Back up the complete profile using System Health and restore only a matching new-format backup. The [Windows 1.13.0.3 acceptance](https://github.com/townlight/townlight/releases/download/townlight-windows-v1.13.0.3/ACCEPTANCE-Windows-1.13.0.3.md) records installed backup and recovery checks.

No automated result certifies ADA compliance, creates an accessible/tagged PDF, approves publication or replaces a qualified translator or ADA coordinator.

## Standalone support service

The separately run FastAPI service provides deterministic checks and planning helpers. Its Spanish and Vietnamese responses are fixed samples, **not translations of the supplied source**. Its deterministic jargon substitutions are separate from the Windows model workflow. A shared write token proves possession of that token; it does not establish an individual staff identity. Standalone audit records show the shared token as the actor for that reason.

Standalone saved-review exports now return a complete Markdown artifact with source, findings and relevant audit provenance, plus its SHA-256. The staff page offers that actual artifact for download. Other form, tagged-PDF, ADA and publishing helpers remain checklists. The standalone service does not acquire Windows draft persistence or native individual-account identity merely because it shares this package.

**Version 0.5.0 · included in Windows MSI 1.13.0.3** Townlight Access is the accessibility, plain-language, multilingual, and ADA Title II review-support module for Townlight.

This manual has two parts. Read the one that fits your role:

- **[Part 1 — For Civic Staff](https://townlight.github.io/manuals/access.html#part-1-for-civic-staff)** — clerks, communicators, ADA coordinators. Plain English, no setup.
- **[Part 2 — For IT & Technical Staff](https://townlight.github.io/manuals/access.html#part-2-for-it-technical-staff)** — architecture, runtime, data model, security, and operations.

------------------------------------------------------------------------

## Part 1 — For Civic Staff

<span id="what-townlight_access-is-for"></span>

### What Townlight Access is for

Townlight Access helps your office put out public notices, forms, and documents that **everyone can read** — and keep a clean record proving you checked. It is a staff tool that gives advice and does the busywork; **you and your ADA coordinator always make the final call.**

### What you can do with it

| You want to… | Townlight Access gives you… |
|----|----|
| Know if a notice is hard to read | A check that flags missing titles, images without descriptions, and dense wording — each with a specific fix |
| Cut the jargon | A plain-language rewrite (e.g. “remit payment prior to the deadline” → “pay before the deadline”) |
| Reach non-English readers | Windows local-model drafts for qualified review; fixed standalone samples do not translate input |
| Publish an accessible form or PDF | A checklist of what an accessible form or tagged PDF needs |
| Handle an ADA Title II review | A step-by-step review-support checklist |
| Answer a records request | A saved, exportable record of every review, with provenance (individual staff identity in Windows; shared-token identity in the standalone service) |

### How you’ll use it day to day

The following browser instructions describe the separately deployed standalone service. For the Windows app, use the Windows staff workflow above. The standalone service has two surfaces:

- The **public checker** is for trying things out — it forgets everything when you leave.
- The **staff workspace** is for keeping a permanent, official record you can produce later.

Your IT team will give you the link to each.

1.  Open the **public checker**. Paste in a draft notice and run the check. You’ll get a list of plain-language fixes — nothing is saved, so it’s a safe place to experiment.
2.  When you’re ready to keep a review on the record, open the **staff workspace** and enter the staff password your IT team gave you (a one-time setup). Save the review — it is saved with a time-stamp and a shared staff access token. The shared token does not identify an individual staff member.
3.  From the staff workspace, **export a records-ready package** for any saved review — ready to hand to a public-records request.

<span id="what-townlight_access-will-not-do"></span>

### What Townlight Access will *not* do

Townlight Access is a tool for your staff, **not a rubber stamp.** It does **not**:

- give legal advice,
- certify ADA compliance,
- issue official translations, or
- publish anything on its own.

A qualified human — your staff, an ADA coordinator, a translator, legal counsel — always reviews and approves before anything goes public. Translations it drafts are **starting points for a human translator**, never the final word.

### Where it stands today

This is **v0.5.0, an early release** we’re being upfront about. It’s solid enough to evaluate and pilot, but it is **not a finished 1.0 and not a compliance guarantee.** (An earlier `v1.0.0` was published by mistake; we pulled it back to an honest sub-1.0 label rather than overstate where the product is.)

------------------------------------------------------------------------

## Part 2 — For IT & Technical Staff

### Overview

The standalone Townlight Access service uses Python/FastAPI and the pinned **Townlight Core 1.3.0.dev6** source. Its deterministic checks do not call a model. The Windows app has a separate authenticated native bridge and local-model path for review advice, rewrite and translation drafts. Those drafts require human review.

### Deployment architecture

The Windows app uses the authenticated native Access bridge, the shared runtime database, individual staff accounts, durable drafts and verified file exports. Back up the complete profile through System Health. The service diagram and configuration below describe the standalone FastAPI package; they do not describe the native Windows screens or their authentication.

```mermaid
flowchart TB
  Resident["Resident<br/>(browser)"] -->|"public, read-only"| Pub["/townlight_access"]
  Staff["City staff<br/>(browser)"] -->|"WebView2 UI"| StaffUI["/townlight_access/staff"]

  subgraph Sup["Tauri supervisor — local machine only"]
    CA["Townlight Access<br/>(FastAPI)"]
    Peers["Peer modules<br/>Townlight Meetings · Townlight Code · Townlight Notice · …"]
    PG[("Bundled PostgreSQL<br/>127.0.0.1:15432")]
  end

  Pub --> CA
  StaffUI --> CA
  CA -->|"DATABASE_URL → townlight_access schema"| PG
  Peers --> PG
  CA -->|"depends on"| Core["Townlight Core 1.3.0.dev6"]
  CA -. "records-export hand-off" .-> Records["Townlight Records"]
  Sup -. "wholesale backup of Data/ (incl. Data/postgres)" .-> Backup[("Backup folder")]
```

### Request & trust model

There are two surfaces with deliberately different trust levels:

- **Public** (`/townlight_access` → `POST /api/v1/townlight_access/analyze`): stateless. Anyone can analyze content; **nothing is persisted and no token is required.**
- **Staff** (`/townlight_access/staff` → `POST .../review`, `POST .../reviews/{id}/records-export`): persistent. Every write requires the **trusted-write token**.

```mermaid
sequenceDiagram
  participant R as Resident (public)
  participant S as City staff
  participant CA as Townlight Access
  participant DB as PostgreSQL (townlight_access schema)

  R->>CA: POST /analyze (no token)
  CA-->>R: findings + fixes (nothing saved)

  S->>CA: POST /review + X-Townlight-Access-Write-Token
  Note over CA: constant-time token check<br/>403 if invalid · 503 if unconfigured
  CA->>DB: insert review + audit row (one transaction)
  CA-->>S: saved review_id + findings

  S->>CA: POST /reviews/{id}/records-export + token
  CA->>DB: write audit_events row
  CA-->>S: records-ready export
```

### Persistence & configuration

Townlight Access resolves its review store in this order:

1.  `TOWNLIGHT_ACCESS_REVIEW_DB_URL` — explicit override (a dev SQLite path or a pre-built Postgres URL).
2.  `DATABASE_URL` — the supervisor-injected async URL (`postgresql+asyncpg://…:15432/…`), converted to a synchronous psycopg2 URL. **This applies when the standalone service is supplied that environment variable.**
3.  **SQLite dev fallback** — `data/townlight_access-reviews.db` under `TOWNLIGHT_ACCESS_DATA_DIR` (default: `./data`), used only when neither variable is set.

| Variable | Purpose |
|----|----|
| `DATABASE_URL` | Shared Townlight Core PostgreSQL (set by the supervisor) — the production default |
| `TOWNLIGHT_ACCESS_REVIEW_DB_URL` | Explicit SQLAlchemy URL override |
| `TOWNLIGHT_ACCESS_DATA_DIR` | Directory for the SQLite dev fallback |
| `TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN` | **Required** server secret for persistent writes |

`townlight_access-db-status` (console script) preflights a database with an explicit URL.

### Data model

Three tables live in the `townlight_access` schema (translated to the default schema on SQLite). Schema setup is non-destructive (`CREATE SCHEMA IF NOT EXISTS` + `metadata.create_all`); the applied migration id is `townlight_access-windows-local-state-v1`.

```mermaid
erDiagram
  accessibility_review_records {
    string   review_id PK
    string   title
    text     body
    bool     has_alt_text
    string   language
    string   status
    json     findings
    text     disclaimer
    datetime created_at
  }
  audit_events {
    string   event_id PK
    string   action
    string   subject_id "soft ref → review_id"
    string   actor
    datetime created_at
  }
  schema_migrations {
    string   schema_version PK
    datetime applied_at
  }
```

### HTTP API

| Method & path | Auth | Persists? | Purpose |
|----|----|----|----|
| `GET /` | — | no | Module status and boundaries |
| `GET /health` | — | no | Package + Townlight Core version |
| `GET /ready`, `GET /api/v1/townlight_access/readiness` | — | no | Persistence readiness gate |
| `GET /townlight_access` | — | no | Public accessibility checker (UI) |
| `GET /townlight_access/staff` | — | no | Staff workspace (UI; never embeds the token) |
| `POST /api/v1/townlight_access/analyze` | — | no | Stateless accessibility analysis |
| `POST /api/v1/townlight_access/review` | **token** | **yes** | Save a review record (+ audit) |
| `GET /api/v1/townlight_access/reviews` | **token** | no | List saved reviews |
| `GET /api/v1/townlight_access/reviews/{id}` | **token** | no | Retrieve a saved review |
| `POST /api/v1/townlight_access/reviews/{id}/records-export` | **token** | **yes** (audit) | Records-ready export (+ audit) |
| `GET /api/v1/townlight_access/integration-contracts` | — | no | Published integration contracts |
| `POST /api/v1/townlight_access/plain-language` | — | no | Deterministic plain-language rewrite |
| `POST /api/v1/townlight_access/language-variant` | — | no | Multilingual draft variant (human-review flagged) |
| `POST /api/v1/townlight_access/forms` | — | no | Accessible form publication checks |
| `POST /api/v1/townlight_access/publishing-workflow` | — | no | Staff publication workflow steps/blockers |
| `POST /api/v1/townlight_access/ada-title-ii` | — | no | ADA Title II review-support checklist |
| `POST /api/v1/townlight_access/tagged-pdf` | — | no | Tagged-PDF heading expectations |
| `POST /api/v1/townlight_access/export` | — | no | Records-ready export checklist (stateless) |

**Token-guarded persistence** requires the `X-Townlight-Access-Write-Token` header matching `TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN` (compared in constant time; non-ASCII tokens sent as UTF-8 are supported. Browsers encode header values as latin-1, so a token containing characters outside latin-1 cannot be sent from the staff page; use such a token only with non-browser clients) for both reads (`GET /api/v1/townlight_access/reviews`, `GET /api/v1/townlight_access/reviews/{review_id}`) and writes (`POST /api/v1/townlight_access/review`, `POST /api/v1/townlight_access/reviews/{review_id}/records-export`). Missing/invalid → `403`; guard not configured → `503` (fails closed). The server token is never embedded in served HTML — the staff page provides a field where an operator pastes it; it is kept only in the browser session and sent on saved-review reads, save, and export.

### Security

- **Authentication boundary:** all persistence routes (both reads and writes) require the trusted-write token; stateless-analysis and public read routes are open. The desktop supervisor binds the service to the local machine.
- **Audit trail:** every persistent write/export writes an `audit_events` row (action, subject, actor, timestamp). `review.create` is committed atomically with the review record.
- **Determinism:** no model/LLM calls and no outbound network calls; checks are pure functions.
- **Backups:** review and audit data live in the shared Postgres cluster, captured by the supervisor’s wholesale `Data/` backup. Durability is covered by the test suite (a Postgres reconnect round-trip for the default store; a SQLite file backup/restore round-trip for the dev fallback).

### Operations

Readiness: poll `GET /ready` (or `/api/v1/townlight_access/readiness`) — `ready` when the schema can be created and verified.

### Developer setup (not needed for the Windows installer)

```bash
python -m pip install -e ".[dev]"
```

### Integration

Townlight Access **depends on Townlight Core**; Townlight Core does not depend on Townlight Access. It publishes integration contracts at `/api/v1/townlight_access/integration-contracts`, hands records exports to **Townlight Records**, and provides accessibility support to downstream publishers (zone, plan, permit, inspect, grants, procure).

### Release status

`v0.5.0` is an early release. Install, authorization, audit logging and backup checks passed. Access 0.5.0 is included in Windows MSI 1.13.0.3. See the [Historical 1.8.1.1 Access acceptance](https://github.com/townlight/townlight/releases/download/townlight-windows-v1.8.1.1/ACCEPTANCE-Windows-1.8.1.1.md). The earlier `v1.0.0` tag was published in error and is retained only as historical evidence.


## Agent-Ready Standard v1.0

Townlight Access implements the [ForkCommons Agent-Ready Standard v1.0](https://github.com/forkcommons/.github/blob/main/docs/AGENT-READY-STANDARD.md). The tagged Windows release `townlight-windows-v1.13.0.3` is Level 1 (`install-manifest.json`); unreleased `main` adds Level 3 discovery and operator controls (`docs/AGENT-API.md`).

- Discovery: `GET /robots.txt`, `GET /llms.txt`, `GET /api/v1/public/openapi.json`.
- Public routes: `GET /`, `GET /health`, `GET /ready`, `GET /api/v1/townlight_access/readiness`, `GET /api/v1/townlight_access/integration-contracts`, `GET /townlight_access`, and the public accessibility helper POST routes `POST /api/v1/townlight_access/analyze`, `POST /api/v1/townlight_access/plain-language`, `POST /api/v1/townlight_access/language-variant`, `POST /api/v1/townlight_access/forms`, `POST /api/v1/townlight_access/publishing-workflow`, `POST /api/v1/townlight_access/ada-title-ii`, `POST /api/v1/townlight_access/tagged-pdf`, and `POST /api/v1/townlight_access/export` (the POST-only routes are excluded from the public OpenAPI schema).
- Operator controls (human operator write-token session only; API-only on unreleased `main`, dedicated UI/CLI pending): `/api/v1/agent/policy`, `/api/v1/agent/tokens`, `DELETE /api/v1/agent/tokens/{id}`, `/api/v1/agent/audit`.
- Delegated agent MCP endpoint: `POST /api/v1/agent/mcp` (default off; scoped `Authorization: Bearer tl_agent_...` tokens; tool `access_health`).
- Human-only gates: the staff workspace and persisted accessibility review routes (`/townlight_access/staff`, `POST /api/v1/townlight_access/review`, `GET /api/v1/townlight_access/reviews`, `GET /api/v1/townlight_access/reviews/{review_id}`, `POST /api/v1/townlight_access/reviews/{review_id}/records-export`), Agent Access policy/token/audit controls, and API docs (`/openapi.json`, `/docs`, `/redoc`) are blocked for delegated agent Bearer tokens. All four persistence routes require the `X-Townlight-Access-Write-Token` header (both reads and writes); callers without a valid token receive `403`, even when public agent access is off.
- Turning public agent access off also blocks the shared public routes `/`, `/ready`, `/api/v1/townlight_access/readiness`, `/api/v1/townlight_access/integration-contracts`, `/townlight_access`, and the public accessibility helper POST routes for human visitors until it is turned back on; `/health` and `/robots.txt` remain available, and the staff workspace and persistence routes keep working (the persistence routes still require the write token). Public rate limiting uses one shared per-client bucket across discovery and the public routes (default 60 requests/minute, `TOWNLIGHT_ACCESS_AGENT_RATE_LIMIT_PER_MINUTE`).

The existing `X-Townlight-Access-Write-Token` header (`TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN`) gates all four persistence routes (`POST /api/v1/townlight_access/review`, `GET /api/v1/townlight_access/reviews`, `GET /api/v1/townlight_access/reviews/{review_id}`, `POST /api/v1/townlight_access/reviews/{review_id}/records-export`) and the Agent Access operator routes; callers without a valid token receive `403` on both reads and writes, even when public agent access is off. The write token proves possession of the shared token and does not establish an individual staff identity. These Agent Access controls are part of the unreleased standalone service API on `main`, not the Windows app. See [docs/AGENT-API.md](docs/AGENT-API.md) and [install-manifest.json](install-manifest.json).

## Source package installation

Use locally built wheels from the exact component sources in the corresponding-source companion and verify their hashes. Do not relabel historical release assets. **Developer and package-maintainer check only.** Installing these Python packages from locally built wheels is a developer/package check;
the signed Windows MSI and its installed acceptance remain separate.

In a new Windows virtual environment, replace the example wheel-directory path
with your locally built wheel directory from the matching pinned source and verify its SHA256 manifest:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
$wheelDir = (Resolve-Path '<built-wheel-directory>').Path
python -m pip install (Join-Path $wheelDir 'townlight_core-1.3.0.dev6-py3-none-any.whl')
python -m pip install (Join-Path $wheelDir 'townlight_access-0.5.0-py3-none-any.whl')
python -c "import townlight_access; from importlib.metadata import version; print(version('townlight-access'))"
```

Expected principal import: `townlight_access`; expected distribution version:
`0.5.0`. Use a fresh empty database/profile for workflow testing. Existing
city data and the previous release remain untouched; no in-place upgrade or
old-import compatibility shim is supplied.

## License

Code: Apache-2.0. See [LICENSE](LICENSE); historical grants are retained under docs/licensing/history.
Documentation is CC BY 4.0.

Current owned code: Apache-2.0. Historical grants retained under docs/licensing/history.
