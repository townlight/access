#!/usr/bin/env bash
set -euo pipefail

required=(
  "README.md"
  "README.txt"
  "CHANGELOG.md"
  "CONTRIBUTING.md"
  "LICENSE"
  "LICENSE-CODE"
  "LICENSE-DOCS"
  ".gitignore"
  "AGENTS.md"
  "USER-MANUAL.md"
  "SECURITY.md"
  "SUPPORT.md"
  "CODE_OF_CONDUCT.md"
  ".github/PULL_REQUEST_TEMPLATE.md"
  ".github/ISSUE_TEMPLATE/bug_report.md"
  ".github/ISSUE_TEMPLATE/feature_request.md"
  ".github/ISSUE_TEMPLATE/config.yml"
  "docs/RECONCILIATION.md"
  "docs/MILESTONES.md"
  "docs/IMPLEMENTATION_PLAN.md"
  "docs/github-discussions-seed.md"
  "MILESTONE_0_7_DONE.md"
  "docs/index.html"
  "pyproject.toml"
  "townlight_access/__init__.py"
  "townlight_access/main.py"
  "townlight_access/access_review.py"
  "townlight_access/db_admin.py"
  "townlight_access/plain_language.py"
  "townlight_access/multilingual.py"
  "townlight_access/exports.py"
  "townlight_access/workflows.py"
  "townlight_access/public_ui.py"
  "townlight_access/agent_ready.py"
  "install-manifest.json"
  "docs/AGENT-API.md"
  "docs/llms.txt"
  "tests/test_agent_ready.py"
)

echo "==> Required-artifact check"
for file in "${required[@]}"; do
  if [[ ! -f "$file" ]]; then
    echo "FAIL: missing required artifact: $file" >&2
    exit 1
  fi
done

echo "==> Current-facing shipped/planned truth check"
current_files=("README.md" "README.txt" "USER-MANUAL.md" "docs/index.html")
bad_markers=(
  "townlight_access is shipping"
  "Shipping v0.1.0"
  "certified ADA compliance is available"
  "legal advice is available"
  "live LLM calls are available"
  "production translation is available"
  "document ingestion is available"
)

for file in "${current_files[@]}"; do
  for marker in "${bad_markers[@]}"; do
    if grep -Fqi "$marker" "$file"; then
      echo "FAIL: stale/planned-as-shipped marker '$marker' found in $file" >&2
      exit 1
    fi
  done
done

echo "==> Persistence-route truth check"
# The two saved-review read routes are token-guarded. Any document that says otherwise is a
# route-truth failure: an operator who trusts it will expose saved accessibility reviews.
persistence_falsehoods=(
  "have no token check"
  "no token check and are open"
  "persistence read routes are open"
)
for file in "README.md" "README.txt" "USER-MANUAL.md" "USER-MANUAL.txt" "docs/index.html" "docs/llms.txt" "docs/AGENT-API.md"; do
  for marker in "${persistence_falsehoods[@]}"; do
    if grep -Fqi "$marker" "$file"; then
      echo "FAIL: persistence-route falsehood '$marker' found in $file" >&2
      exit 1
    fi
  done
done

echo "==> Saved-review read routes must be documented as token-guarded"
# Route-table/list rows only: a row that documents a saved-review read route must
# carry a token in its auth column and must not carry the em-dash "no auth" marker.
# Prose that merely quotes the path is not a claim about the auth column, so it is
# deliberately excluded (an earlier version of this check flagged prose and failed).
# The leading character class allows the "|" of a markdown table row and the
# indentation of the plain-text tables in README.txt and USER-MANUAL.txt.
read_route_row_re='^[[:space:]|]*`?GET /api/v1/townlight_access/reviews([[:space:]`/|]|$)'
for file in "README.md" "README.txt" "USER-MANUAL.md" "USER-MANUAL.txt"; do
  rows=$(grep -E "$read_route_row_re" "$file" || true)
  if [ -z "$rows" ]; then
    echo "FAIL: $file no longer documents GET /api/v1/townlight_access/reviews" >&2
    exit 1
  fi
  unauthenticated=$(printf "%s\n" "$rows" | grep -F "—" || true)
  if [ -n "$unauthenticated" ]; then
    echo "FAIL: $file still lists a saved-review read route as unauthenticated" >&2
    exit 1
  fi
  untokend=$(printf "%s\n" "$rows" | grep -Fv "token" || true)
  if [ -n "$untokend" ]; then
    echo "FAIL: $file documents a saved-review read route without a token" >&2
    exit 1
  fi
done

echo "==> Saved-review detail route must still be documented"
# The check above is satisfied by the list route alone, so the {id} row could be
# deleted from every document and the guard would still pass. Require it explicitly.
detail_route_row_re='^[[:space:]|]*`?GET /api/v1/townlight_access/reviews/\{id\}`?[[:space:]|]'
for file in "README.md" "README.txt" "USER-MANUAL.md" "USER-MANUAL.txt"; do
  if ! grep -Eq "$detail_route_row_re" "$file"; then
    echo "FAIL: $file no longer documents GET /api/v1/townlight_access/reviews/{id}" >&2
    exit 1
  fi
done

echo "VERIFY-DOCS: PASSED"
