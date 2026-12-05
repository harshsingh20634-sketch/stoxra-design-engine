# STOXRA continuity workspace

The workspace keeps a persistent project conversation across separate OpenAI Responses API requests. The SQLite checkpoint CLI remains available for existing task databases. The workspace has its own schema and does not automatically import or modify those databases.

## Run locally

Use Python 3.10 or later and run these commands from the repository root. Generate a distinct, random bearer token per user and load credentials through your private environment or secret manager. Keep all database files, token configuration, unpublished artifacts and project memory outside this checkout.

```sh
mkdir -m 700 -p ~/.stoxra-private
export STOXRA_DATABASE="$HOME/.stoxra-private/workspace.sqlite"
export STOXRA_MODELS='{"gpt-6.2-astra":{"window":32000,"input_budget":12000,"output":2048}}'
# Load STOXRA_USERS as a JSON object mapping usernames to bearer tokens.
# Load OPENAI_API_KEY in the worker environment.
python -m continuity.server project operator editorial "STOXRA Editorial"
python -m continuity.server serve --port 8000
# In a separate process with equivalent model and database configuration:
python -m continuity.server worker
```

Open http://127.0.0.1:8000 and sign in with the operator token. The model limits shown are conservative application settings. Confirm account access, actual model limits, and the configured application rates before running with live billing. Set optional `input_usd_per_million` and `output_usd_per_million` per model for cost estimates. Missing usage from interrupted or cancelled requests can make the displayed total lower than actual API cost.

For a shared installation, install `continuity/requirements-postgres.txt` and use a private `postgresql://` DSN. Use separate API and worker service processes, a private HTTPS reverse proxy, restricted database credentials, encrypted storage and backups, and service supervision. The bundled HTTP server binds to loopback for local use. Treat it as a development server. Authentication uses operator-provisioned bearer tokens and project ownership. A production identity provider, deploy configuration, monitoring and operational hardening are separate release work.

## Memory and review

The private database retains full messages and previous memory revisions. Register current records with optimistic revision checks. Scope labels describe record purpose. Project ownership sets the access boundary for all records, including records labeled global. An operator can inspect revision history in the database.

```sh
python -m continuity.server remember operator editorial DESIGN_RULES header brand /private/header.txt --expected 0 --pin
python -m continuity.server artifact operator editorial /private/preview.html
# Save the printed SHA-256 digest to a private file without a trailing newline.
python -m continuity.server remember operator editorial PAGES_REGISTRY blog:632 artifact /private/digest.txt --expected 0
```

Download the standalone artifact before reviewing it. Preview approvals record the authenticated owner, page reference, revision, artifact digest and timestamp. A later revision supersedes prior approvals. Preview approval does not submit a Blog Manager publication request.

A fresh, stateless Responses request uses `store: false`. The worker reconstructs the current instruction, exact pinned records, recent turns, and lexically relevant records or older excerpts. The byte-based context budget is conservative and preserves pinned records exactly. A protected payload that exceeds the budget blocks the turn. Message originals remain in the database. Prior model answers and external records are supplied as data. Pin exact instructions, decisions, financial assumptions and evidence that must survive rotation. Semantic embeddings and model-generated rolling summaries are future work.

The queue issues one leased model request per claimed turn. An expired worker lease marks the outcome uncertain and discards stale result commits. Resume is explicit and bounded to three attempts, and a project can start at most 30 attempts per UTC day. Cancel prevents the result from being applied; it cannot undo an in-flight API charge. Request keys de-duplicate API submissions with the same payload. Reusing a key with a different payload produces a conflict.

## Integration status

- The GitHub panel checks the configured design-engine feature branch with the public read API. The frontend reuses repository design tokens and uses a text label until an approved logo is configured.
- The optional Blog Manager panel shows owned page metadata and lifecycle status through the official Python MCP SDK. Install `continuity/requirements-mcp.txt` and provision `STOXRA_BLOG_MANAGER` as a private JSON map from project IDs to objects with `url` and `token` properties. The HTTPS URL must be a supported Streamable HTTP MCP endpoint exposing `list_website_pages`; Work Mode's authenticated session does not transfer to a deployed process. The panel calls only that read tool and discards HTML, CSS, JavaScript and media. Use Blog Manager directly to verify the exact CMS revision and reconcile published status before starting replacement work. The runtime executes no CMS mutations and has no Algo service adapter.
- Existing skill ownership remains S004 for project context, S012 for checkpoints, S016 for budget, S018 for handovers, S009 for recovery, S023 for registry review, and S024/M001 for the website workflow. The workspace is a persistence and response runtime. Native skills are not automatically loaded or invoked by OpenAI API requests.
- General task dependency graphs, step-level orchestration, external write reconciliation, automatic publication, ergonomic migration of legacy tasks and production deployment are outside this initial runtime.

## Verify

```sh
python -m unittest discover -s continuity -v
node --check continuity/ui/workspace.js
```

The original tests still cover the legacy SQLite CLI. Workspace tests cover access isolation, revision-bound artifact review, request replay, worker lease fencing, bounded context, protected-state overflow and execution controls. Set `STOXRA_TEST_POSTGRES` to a dedicated disposable PostgreSQL test database to run the workspace suite against PostgreSQL. CI includes that database target. Unit tests inject model responses and incur no API costs.

## Existing checkpoint CLI

```sh
python continuity/engine.py --db ~/.stoxra-private/state.db add demo-page "Example article"
python continuity/engine.py --db ~/.stoxra-private/state.db transition demo-page 0 running --checkpoint "Gather verified sources"
python continuity/engine.py --db ~/.stoxra-private/state.db context demo-page
```
