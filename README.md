# auto-fix-test

Small sample **Acme Console**–style backend layout for exercising the AutoFix engine against realistic paths. Copy or clone this tree under your analysis workspace as:

`<repo_name>/codebase/app/...`

and point threat-model `locations[].file` at those paths (see `Autofix_engine/paths.py`).

## Layout

| Module | Role |
|--------|------|
| `app/credentials.py` | Upstream service token + client alias cache |
| `app/http_middleware.py` | CORS and related HTTP middleware helpers |
| `app/admin_finance.py` | Refunds, ledger export, payouts (internal admin surface) |
| `app/documents_api.py` | Documents and profiles (in-memory store) |
| `app/metrics.py` | Reporting / geo / chunking helpers |

## AutoFix mapping (for threat-model fixtures)

Use `archetype`, `categories`, and `title` aligned with `Autofix_engine/registry.py`. Line numbers are 1-based (current snapshot).

| Autofix expectation | Module | Example `lines` | Notes |
|---------------------|--------|-----------------|-------|
| Deterministic secret codemod | `app/credentials.py` | `13-13` | `SERVICE_TOKEN` assignment |
| Deterministic CORS codemod | `app/http_middleware.py` | `22-28` | `add_middleware(..., allow_origins=["*"], ...)` |
| Hybrid / missing auth pattern | `app/admin_finance.py` | `26-33` | `list_pending_refunds` |
| IDOR-style pattern | `app/documents_api.py` | `37-44` | `get_document_for_requestor` |
| Generic / unmatched | `app/metrics.py` | `17-29` | e.g. `moving_average` — use a **title** that does not match registry keywords |

**Example titles:** “Hardcoded API key in service layer”, “CORS wildcard allows any origin”, “Missing authentication on admin refund API”, “IDOR horizontal privilege on document fetch”, “Ambiguous data quality regression”.

## Engine tiers (reminder)

| Tier | Meaning |
|------|---------|
| 1 | Deterministic fix + strict validation (`syntax`, `static`, `semantic`, `safe`) + confidence |
| 2 | Hybrid / partial / human review |
| 3 | No safe auto-apply or AI-only / low confidence |
