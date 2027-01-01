# Changelog

> Windows delivery: this package is included in [MSI 1.7.0.1](https://github.com/townlight/townlight/releases/tag/townlight-beta-1-windows-1.7.0.1); [installed acceptance](https://github.com/townlight/townlight/releases/download/townlight-beta-1-windows-1.7.0.1/ACCEPTANCE-Windows-1.7.0.1.md) applies only to the identified artifact. Earlier entries retain their original release context.


## [0.5.0] - Unreleased naming candidate

- License: versions already released keep the license they shipped with (AGPL-3.0-only); new versions are Apache-2.0 for code and CC BY 4.0 for documents.

- Rename the principal distribution/import to the Townlight Access identities and pair with Townlight Core 1.3.0.dev2.
- Preserve complete saved review exports and durable source/output draft provenance in the Windows workflow; distinguish standalone samples from model-generated translations.
- Fresh-install candidate only; no legacy database upgrade or import shim. Existing data and historical release identities are preserved.
- Signed Windows installer acceptance and publication remain pending; source implementation is not installed verification.


All notable changes to Townlight Access will be documented in this file.

The format follows Keep a Changelog, and this project follows Semantic Versioning.

## [Unreleased]

### Added

- ForkCommons Agent-Ready Standard v1.0 wiring (`townlight_access/agent_ready.py`): runtime discovery endpoints (`/robots.txt`, `/llms.txt`, `/api/v1/public/openapi.json`), operator-managed public-agent policy and shared per-client rate limit, scoped delegated Bearer tokens, the `POST /api/v1/agent/mcp` JSON-RPC endpoint with the `access_health` tool, persisted bounded agent audit log, human-only gates for the staff workspace/persistence routes and agent administration, `install-manifest.json`, `docs/AGENT-API.md`, `docs/llms.txt`, and regression tests.

### Changed

- Aligned the pinned shared dependency to `townlight-core==1.3.0.dev6` (commit `90b54c3c56205173c70246b195e1f9bd1f5bd2a1`) and updated README, user manual, and CI verification surfaces accordingly.

### Fixed

- Pre-existing debt closure: `GET /api/v1/townlight_access/reviews` and `GET /api/v1/townlight_access/reviews/{review_id}` now require the `X-Townlight-Access-Write-Token` header. Both read routes were open before this release; they now answer `403` for a missing or wrong token and `503` when the guard is unconfigured. The staff page sends the token on saved-review reads and reports the server's own message and fix string when a read is refused.
- Audit round 1 (security): the received token header is compared as raw bytes against both the UTF-8 and the latin-1 byte forms of the configured token. HTTP header values are octets and Starlette decodes them as latin-1, so a token configured with non-ASCII characters was previously mangled on the wire and refused - every such token got a `403`. Regression-tested for both the raw-UTF-8 and the latin-1-decoded wire forms.
- Audit round 2 (security): the latin-1 candidate form is skipped when the configured token does not encode to latin-1, instead of being produced with `errors="ignore"`. Lossy encoding dropped every character outside latin-1 and left the surviving fragment accepted, so a configured token such as `пароль1` also admitted the bare header `1`. A token containing characters outside latin-1 now has exactly one accepted wire form: its UTF-8 bytes. Regression-tested end to end.
- Audit round 1 (docs): README.md, README.txt, USER-MANUAL.md and USER-MANUAL.txt claimed the saved-review read routes are open. They were open until this release. All four documents now say the read routes require the token, and `docs/AGENT-API.md`, `docs/llms.txt`, the request-time agent-card transform in `townlight_access/agent_ready.py` and `install-manifest.json` state the `503` fail-closed case for an unset or empty token.
- Audit round 1 (accuracy): nine documents said "all five persistence routes" and then listed four. There are four token-guarded persistence routes; `require_agent_operator` in `townlight_access/agent_ready.py` is a dependency, not a route. The count now reads "four" everywhere.
- Audit round 1 (build guard): `scripts/verify-docs.sh` grew two checks - a false "read routes are open" marker, and a check that every saved-review read-route row in the route tables is marked `token` - so the wrong claim cannot silently come back. Audit round 2 widened the row match so it also covers the `/reviews/{review_id}` row, which the original pattern skipped.
- Audit round 1 (UI): the staff UI fetches the saved-review list without a token, so a `403` escaped the `try` block and left the page on "Loading..." with no message. It now reports the server detail, including the `fix` string on a `503`.
- Audit round 2 (UI): the staff page no longer keeps the warning styling on the saved-review list after a later successful load, and the page no longer claims that only saving and exporting need the token.
- Audit round 1 (CI): `.github/workflows/update-keeper.yml` is pinned to a commit SHA. `townlight/.github` publishes no version tags, so the pin records the SHA and the reason in a comment instead of a `# vX.Y.Z` note. The remaining unpinned action SHAs now carry their resolved version tags.
- Audit round 1 (tests): regression tests for the latin-1 token form and for the unset-token `503` on every persistence route.

## [0.4.0] - 2026-06-28

City-core hardening: closes probe gaps #2 (authz), #3 (audit), and #4 (backup/restore), and makes the shared CivicCore PostgreSQL the default review store.

### Added

- Added a trusted-write guard: persistent writes (`POST /api/v1/civicaccess/review`, `POST /api/v1/civicaccess/reviews/{id}/records-export`) now require the `CIVICACCESS_TRUSTED_WRITE_TOKEN` server secret, sent as the `X-CivicAccess-Write-Token` header. Missing/invalid token returns 403; unconfigured guard fails closed with 503. (Probe gap #2.)
- Added `POST /api/v1/civicaccess/analyze`: a stateless, public, no-persistence accessibility check. The public `/civicaccess` surface now uses it, so public users can no longer write city records.
- Added a persisted `audit_events` table and module audit events on writes/exports: `review.create` is committed atomically in the same transaction as the review record; `review.records_export` emits a standalone audit row on export. (Probe gap #3.)
- Added durability proofs: a Postgres reconnect round-trip for the default store (review + audit survive a fresh engine) and a SQLite dev-fallback backup/restore round-trip. (Probe gap #4.)
- Added a mandatory PostgreSQL release gate: `verify-release.sh` and CI require `CIVICACCESS_POSTGRES_TEST_URL` so PostgreSQL persistence coverage cannot be skipped, plus `tests/test_postgres_persistence.py`.

### Changed

- Defaulted the review store to the shared CivicCore PostgreSQL: the module reads the supervisor's `DATABASE_URL` (asyncpg) and derives a sync psycopg2 URL. `CIVICACCESS_REVIEW_DB_URL` still overrides; SQLite is now an explicit dev fallback rather than the default.
- Moved `psycopg2-binary` from dev/optional dependencies to a runtime dependency so the PostgreSQL default works out of the box.
- Renamed the schema migration id to `civicaccess-windows-local-state-v1` to match the CivicCore Windows Local module convention.
- Staff `/civicaccess/staff` surface sends an operator-supplied write token (entered in the UI, kept in the browser session) on save and export. The server secret is never embedded in served HTML.

## [0.3.0] - 2026-06-25

### Added

- Added default local SQLite review persistence so installed CivicAccess is ready without hidden environment setup.
- Added `/civicaccess/staff` for saved review queue, readiness, integration contracts, and records-ready export operations.
- Added `GET /api/v1/civicaccess/reviews`, `POST /api/v1/civicaccess/reviews/{review_id}/records-export`, and `GET /api/v1/civicaccess/integration-contracts`.

### Changed

- Aligned CivicAccess to the published CivicCore v1.2.0 release wheel and SHA256.
- Wired the public `/civicaccess` review form to the accessibility review API.
- Added local schema status and `/ready` readiness gates for review-record persistence.
- Added bounded request models and actionable validation errors for public API payloads.
- Changed readiness from environment-gated optional persistence to default local persistence with explicit override support.

## [0.2.0] - 2026-05-21

### Corrected

- Corrected the false `v1.0.0` release label after the independent CivicSuite release-integrity audit found CivicAccess does not meet the Section 2 FINISHED and SHIPPING bar.
- Set the honest current label to `v0.2.0` and superseded the mistaken `v1.0.0` posture without deleting the historical record.
- Current classification: scaffold - deterministic accessibility/plain-language support exists, but real AI, real municipal data/search, production-grade frontend, and public-use gate proof remain absent.
- CivicAccess must not be described as finished, shipping, city-ready, product-ready, or public-use ready until a future independent audit signs off against the full Section 2 gate.

## [1.0.0] - 2026-05-21

### Added

- Public-use CivicAccess support release covering accessible forms, accessible publishing workflow checks, WCAG-aligned review support, plain-language rewrites, multilingual draft variants, ADA Title II review-support packages, tagged-PDF expectations, records-ready exports, and a functional `/civicaccess` UI.
- New deterministic workflow endpoints for forms, publishing workflow, ADA Title II review support, and tagged-PDF expectations.
- Adversarial tests for empty content, unsupported language placeholders, unsupported export formats, blocked publishing workflows, missing persisted records, unavailable persistence, and non-certification boundaries.
- Browser QA evidence for desktop and mobile public UI states.

### Changed

- Aligned CivicAccess to `civiccore==1.1.0`.
- Updated release gates, CI, documentation, and package artifacts for `1.0.0`.

## [0.1.1] - 2026-04-28

### Added

- Production-depth accessibility review persistence slice with `CIVICACCESS_REVIEW_DB_URL`, persisted review requests/findings, and retrieval by `review_id`.

### Changed

- Aligned CivicAccess to `civiccore==0.3.0` while preserving the v0.1 accessibility foundation behavior.
- Updated version surfaces, release gate, CI CivicCore wheel install, documentation, and health-contract tests for the v0.1.1 dependency-alignment release.

## [0.1.0] - 2026-04-27

### Added

- Professional repository scaffold, documentation, issue templates, PR template, and release gates.
- FastAPI runtime foundation with root, health, and public UI endpoints.
- Deterministic sample accessibility review with WCAG-aligned actionable findings.
- Plain-language rewrite helper with human-review boundary.
- Multilingual variant helper with human-review boundary.
- Records-ready accessible export checklist.
- Accessible public sample UI at `/civicaccess` with browser QA coverage.
