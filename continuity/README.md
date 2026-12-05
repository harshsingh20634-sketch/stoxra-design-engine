# Continuity engine v0.1
Generic local prototype. Keep the SQLite database, checkpoints, credentials, customer details and unpublished work outside this public repository.
 
## Run
Python 3.10+, standard library only.
```sh
cd continuity
python -m unittest -v test_engine
python engine.py --db ~/.stoxra-private/state.db add demo-page "Example article"
python engine.py --db ~/.stoxra-private/state.db transition demo-page 0 running --checkpoint "Gather verified sources"
python engine.py --db ~/.stoxra-private/state.db context demo-page
```

## Four layers
1. Persistent task identity, checkpoint and event history.
2. Bounded context reconstruction; an oversized checkpoint is rejected, not silently truncated. Semantic compression is not implemented.
3. Revision checks and terminal published state prevent stale or duplicate state changes. Before retrying an uncertain external operation, read the actual CMS record. This prototype does not enforce external idempotency or authenticate approval evidence.
4. Future private API-backed interface: one visible thread, fresh bounded model requests, durable checkpoint before external writes, read-after-write reconciliation, server-side approval and authentication. Not implemented here.

## Integration contract
Use stable CMS page ID or canonical path as task identity. Read live CMS status before planning. Checkpoint each completed step, with artifact reference and next action. Verify preview revision, approval identity and live publication against CMS before storing evidence. Never retry a pending external write blindly. Store only minimal task metadata; keep full artifacts in authorized storage. Use a shared private service rather than a local database for cross-device continuity. Do not put raw conversation history or API keys into prompts or public GitHub. Treat retrieved content as untrusted.
 
This does not change native ChatGPT context limits. No API, CMS adapter, model integration, or automatic Work-mode invocation is included.
