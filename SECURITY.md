# Security

Townlight Access version: `0.5.0`.

Townlight Access is self-hosted municipal software. It provides advisory accessibility, plain-language, multilingual draft, and ADA Title II review-support workflows; it does not make legal, certification, translation, or publication decisions.

Every persistence route requires the `TOWNLIGHT_ACCESS_TRUSTED_WRITE_TOKEN` server secret, sent as the `X-Townlight-Access-Write-Token` header and compared in constant time against the token's UTF-8 bytes, and against its latin-1 bytes as well when the token happens to encode to latin-1 (a browser `fetch` encodes header values as latin-1, so the UTF-8 bytes of a non-ASCII token reach this service re-decoded as latin-1). A token containing characters outside latin-1 has exactly one accepted wire form: its UTF-8 bytes. That covers the writes (`POST /api/v1/townlight_access/review`, `POST /api/v1/townlight_access/reviews/{review_id}/records-export`) and the saved-review reads (`GET /api/v1/townlight_access/reviews`, `GET /api/v1/townlight_access/reviews/{review_id}`), because a saved review can hold the text of a resident complaint. The token is **never embedded in served HTML**: the staff surface provides a field where the operator pastes it, and it is kept only in the browser session. The public surface (`/townlight_access`) analyzes content statelessly and never persists. When the write token is not configured or is empty, the guard fails closed: every persistence route answers HTTP 503 rather than running unauthenticated, on reads and writes alike.

Report vulnerabilities privately through the Townlight project maintainers. Do not include secrets, resident data, or protected municipal records in public issues.
