"""Durable conversations and a leased queue. All public reads are project-scoped."""
import hashlib
import json
import re
import sqlite3
import time
from uuid import uuid4

from .engine import now

DAILY_ATTEMPTS = 30

REGISTRIES = frozenset("""
MASTER_INSTRUCTIONS PROJECT_STATE PAGES_REGISTRY DESIGN_RULES CHANGELOG HANDOVER
MEDIA_REGISTRY APPROVAL_REGISTRY EXECUTION_HISTORY ERROR_REGISTRY SKILL_REGISTRY
TOOL_REGISTRY
""".split())
SCOPES = frozenset("""
global project preference conversation brand execution decision correction artifact approval external
""".split())

SCHEMA = """
CREATE TABLE IF NOT EXISTS workspace_projects (
    id TEXT PRIMARY KEY, owner TEXT NOT NULL, title TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS workspace_memory (
    project TEXT NOT NULL REFERENCES workspace_projects(id), registry TEXT NOT NULL,
    name TEXT NOT NULL, revision INTEGER NOT NULL, scope TEXT NOT NULL,
    body TEXT NOT NULL, pinned INTEGER NOT NULL, created TEXT NOT NULL,
    PRIMARY KEY (project, registry, name, revision)
);
CREATE TABLE IF NOT EXISTS workspace_turns (
    id TEXT PRIMARY KEY, project TEXT NOT NULL REFERENCES workspace_projects(id),
    request_key TEXT NOT NULL, resource TEXT NOT NULL, prompt TEXT NOT NULL,
    model TEXT NOT NULL, status TEXT NOT NULL, attempt INTEGER NOT NULL DEFAULT 0,
    lease TEXT, deadline DOUBLE PRECISION, response TEXT, metrics TEXT, error TEXT,
    created TEXT NOT NULL, updated TEXT NOT NULL,
    UNIQUE (project, request_key)
);
CREATE TABLE IF NOT EXISTS workspace_events (
    id TEXT PRIMARY KEY, turn_id TEXT NOT NULL REFERENCES workspace_turns(id),
    status TEXT NOT NULL, detail TEXT NOT NULL, created TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS workspace_artifacts (
    project TEXT NOT NULL REFERENCES workspace_projects(id), digest TEXT NOT NULL,
    name TEXT NOT NULL, payload TEXT NOT NULL, created TEXT NOT NULL,
    PRIMARY KEY(project,digest)
);
CREATE TABLE IF NOT EXISTS workspace_approvals (
    project TEXT NOT NULL REFERENCES workspace_projects(id), resource TEXT NOT NULL,
    revision INTEGER NOT NULL, digest TEXT NOT NULL, approver TEXT NOT NULL,
    created TEXT NOT NULL, PRIMARY KEY(project,resource,revision),
    FOREIGN KEY(project,digest) REFERENCES workspace_artifacts(project,digest)
);
CREATE INDEX IF NOT EXISTS workspace_queue ON workspace_turns(status, created);
CREATE INDEX IF NOT EXISTS workspace_thread ON workspace_turns(project, created);
"""

class Conflict(ValueError):
    pass

class Workspace:
    def __init__(self, database):
        self.postgres = database.startswith(("postgresql://", "postgres://"))
        if self.postgres:
            from psycopg import connect
            from psycopg.rows import dict_row
            self.db = connect(database, row_factory=dict_row, autocommit=True)
        else:
            self.db = sqlite3.connect(database, timeout=15, isolation_level=None)
            self.db.row_factory = sqlite3.Row
            self.db.execute("PRAGMA foreign_keys=ON")
            self.db.execute("PRAGMA journal_mode=WAL")

    def close(self):
        self.db.close()

    def query(self, sql, *args):
        if self.postgres:
            sql = sql.replace("?", "%s")
        return self.db.execute(sql, args)

    def init(self):
        for sql in SCHEMA.strip().split(";"):
            if sql.strip():
                self.query(sql)

    def project(self, owner, project, title):
        self.query("""INSERT INTO workspace_projects VALUES (?, ?, ?)
                      ON CONFLICT(id) DO NOTHING""", project, owner, title)
        self.authorize(owner, project)

    def projects(self, owner):
        return [dict(row) for row in self.query(
            "SELECT id,title FROM workspace_projects WHERE owner=? ORDER BY title", owner)]

    def authorize(self, owner, project):
        if not self.query("SELECT 1 FROM workspace_projects WHERE id=? AND owner=?",
                          project, owner).fetchone():
            raise KeyError("Project")

    def memory(self, project):
        return [dict(row) for row in self.query("""
            SELECT m.* FROM workspace_memory m WHERE project=? AND revision=(
                SELECT MAX(revision) FROM workspace_memory n WHERE n.project=m.project
                    AND n.registry=m.registry AND n.name=m.name
            ) ORDER BY pinned DESC, created DESC, registry, name
            """, project)]

    def remember(self, project, registry, name, scope, body, expected, pinned=False):
        if registry not in REGISTRIES or scope not in SCOPES:
            raise ValueError("Unknown registry or scope")
        row = self.query("""
            INSERT INTO workspace_memory (project,registry,name,revision,scope,body,pinned,created)
            SELECT ?,?,?,?,?,?,?,? WHERE COALESCE((
                SELECT MAX(revision) FROM workspace_memory
                WHERE project=? AND registry=? AND name=?
            ),0)=? ON CONFLICT DO NOTHING RETURNING revision
            """, project, registry, name, expected + 1, scope, body, int(pinned), now(),
            project, registry, name, expected).fetchone()
        if not row:
            raise Conflict("Memory revision changed")
        return row["revision"]

    def put_artifact(self, project, name, payload):
        if not 0 < len(payload) <= 8 * 1024 * 1024:
            raise ValueError("Artifact must be between 1 byte and 8 MiB")
        digest = hashlib.sha256(payload).hexdigest()
        self.query("""
            INSERT INTO workspace_artifacts VALUES(?,?,?,?,?)
            ON CONFLICT(project,digest) DO NOTHING
            """, project, digest, name, payload.hex(), now())
        return digest

    def artifacts(self, project):
        return [dict(row) for row in self.query("""
            SELECT digest,name,created FROM workspace_artifacts WHERE project=? ORDER BY created DESC
            """, project)]

    def artifact(self, project, digest):
        row = self.query("""
            SELECT payload FROM workspace_artifacts WHERE project=? AND digest=?
            """, project, digest).fetchone()
        if not row:
            raise KeyError("Artifact")
        payload = bytes.fromhex(row["payload"])
        if hashlib.sha256(payload).hexdigest() != digest:
            raise ValueError("Artifact integrity mismatch")
        return payload

    def approve(self, owner, project, resource, revision, digest):
        self.authorize(owner, project)
        # Only approve the exact currently registered preview. Both the scope
        # and current revision are checked when the decision is recorded.
        row = self.query("""
            INSERT INTO workspace_approvals
            SELECT m.project,m.name,m.revision,a.digest,?,?
            FROM workspace_memory m JOIN workspace_artifacts a
                ON a.project=m.project AND a.digest=m.body
            WHERE m.project=? AND m.registry='PAGES_REGISTRY' AND m.name=?
                AND m.revision=? AND a.digest=?
                AND NOT EXISTS (SELECT 1 FROM workspace_memory newer
                    WHERE newer.project=m.project AND newer.registry=m.registry
                    AND newer.name=m.name AND newer.revision>m.revision)
            ON CONFLICT DO NOTHING RETURNING digest
            """, owner, now(), project, resource, revision, digest).fetchone()
        if not row:
            raise Conflict("Preview changed, is missing, or has already been approved")

    def approvals(self, project):
        return [dict(row) for row in self.query("""
            SELECT a.*,CASE WHEN EXISTS (SELECT 1 FROM workspace_memory m
                WHERE m.project=a.project AND m.registry='PAGES_REGISTRY'
                AND m.name=a.resource AND m.revision>a.revision) THEN 0 ELSE 1 END AS current
            FROM workspace_approvals a WHERE a.project=? ORDER BY a.created DESC
            """, project)]

    def enqueue(self, project, key, resource, prompt, model):
        timestamp = now()
        self.query("""
            INSERT INTO workspace_turns(id,project,request_key,resource,prompt,model,status,created,updated)
            VALUES(?,?,?,?,?,?,'queued',?,?) ON CONFLICT(project,request_key) DO NOTHING
            """, str(uuid4()), project, key, resource, prompt, model, timestamp, timestamp)
        row = dict(self.query("SELECT * FROM workspace_turns WHERE project=? AND request_key=?",
                              project, key).fetchone())
        if (row["resource"], row["prompt"], row["model"]) != (resource, prompt, model):
            raise Conflict("Request key already identifies different work")
        return row

    def turns(self, project):
        return [dict(row) for row in self.query("""
            SELECT id,resource,prompt,model,status,attempt,response,metrics,error,created,updated
            FROM workspace_turns WHERE project=? ORDER BY created,id
            """, project)]

    def events(self, project):
        return [dict(row) for row in self.query("""
            SELECT e.turn_id,e.status,e.detail,e.created FROM workspace_events e
            JOIN workspace_turns t ON t.id=e.turn_id WHERE t.project=? ORDER BY e.created,e.id
            """, project)]

    def _event(self, turn_id, status, detail=""):
        self.query("INSERT INTO workspace_events VALUES(?,?,?,?,?)",
                   str(uuid4()), turn_id, status, detail, now())

    def _begin(self):
        self.query("BEGIN" if self.postgres else "BEGIN IMMEDIATE")

    def claim(self, lease_seconds=180):
        self._begin()
        try:
            expired = self.query("""
                UPDATE workspace_turns SET status='uncertain',lease=NULL,deadline=NULL,updated=?,
                    error='Worker lease expired. Previous model usage is unknown.'
                WHERE status='running' AND deadline<=? RETURNING id
                """, now(), time.time()).fetchall()
            for row in expired:
                self._event(row["id"], "uncertain", "Worker lease expired")
            # Serialize claims around the project row so turns see prior results in order.
            lock = " FOR UPDATE OF p SKIP LOCKED" if self.postgres else ""
            candidate = self.query("""
                SELECT t.id FROM workspace_turns t JOIN workspace_projects p ON p.id=t.project
                WHERE t.status='queued' AND NOT EXISTS (
                    SELECT 1 FROM workspace_turns other WHERE other.project=t.project
                    AND other.status='running'
                 ) AND (
                    SELECT COUNT(*) FROM workspace_events e
                    JOIN workspace_turns a ON a.id=e.turn_id
                    WHERE a.project=t.project AND e.status='running' AND e.created>=?
                ) < ? ORDER BY t.created,t.id LIMIT 1
                """ + lock, now()[:10], DAILY_ATTEMPTS).fetchone()
            job = None
            if candidate:
                row = self.query("""
                    UPDATE workspace_turns SET status='running',attempt=attempt+1,lease=?,
                        deadline=?,updated=?,error=NULL WHERE id=? AND status='queued'
                        AND NOT EXISTS (SELECT 1 FROM workspace_turns other
                            WHERE other.project=workspace_turns.project AND other.status='running')
                        AND (SELECT COUNT(*) FROM workspace_events e
                            JOIN workspace_turns a ON a.id=e.turn_id WHERE
                            a.project=workspace_turns.project AND e.status='running' AND e.created>=?
                        ) < ? RETURNING *
                    """, str(uuid4()), time.time() + lease_seconds, now(), candidate["id"],
                    now()[:10], DAILY_ATTEMPTS).fetchone()
                if row:
                    job = dict(row)
                    self._event(job["id"], "running")
            self.query("COMMIT")
            return job
        except BaseException:
            self.query("ROLLBACK")
            raise

    def finish(self, job, status, response=None, metrics=None, error=None):
        self._begin()
        try:
            row = self.query("""
                UPDATE workspace_turns SET status=?,response=?,metrics=?,error=?,updated=?,
                    lease=NULL,deadline=NULL WHERE id=? AND lease=? AND status='running'
                    RETURNING id
                """, status, response, json.dumps(metrics) if metrics else None, error, now(),
                job["id"], job["lease"]).fetchone()
            if row:
                self._event(job["id"], status, error or "")
            self.query("COMMIT")
            return bool(row)
        except BaseException:
            self.query("ROLLBACK")
            raise

    def control(self, project, turn_id, action):
        transitions = {
            "pause": ("paused", ("queued",)),
            "resume": ("queued", ("paused", "failed", "uncertain")),
            "cancel": ("cancelled", ("queued", "paused", "running", "failed", "uncertain")),
        }
        if action not in transitions:
            raise ValueError("Unknown action")
        target, allowed = transitions[action]
        self._begin()
        try:
            row = self.query("""
                SELECT status,attempt FROM workspace_turns WHERE project=? AND id=?
                """, project, turn_id).fetchone()
            if not row or row["status"] not in allowed or (action == "resume" and row["attempt"] >= 3):
                raise Conflict("Action unavailable for current turn state")
            updated = self.query("""
                UPDATE workspace_turns SET status=?,lease=NULL,deadline=NULL,updated=?
                WHERE project=? AND id=? AND status=? AND attempt=? RETURNING id
                """, target, now(), project, turn_id, row["status"], row["attempt"]).fetchone()
            if not updated:
                raise Conflict("Turn state changed")
            self._event(turn_id, target, action)
            self.query("COMMIT")
        except BaseException:
            self.query("ROLLBACK")
            raise


def terms(text):
    return set(re.findall(r"\w{2,}", text.casefold()))


def assemble(job, memory, history, budget):
    """Keep protected records exact. Compact older chat into referenceable excerpts."""
    required = {
        "task": {"id": job["id"], "resource": job["resource"]},
        "protected_memory": [record for record in memory if record["pinned"]],
        "conversation": [],
        "retrieved_memory": [],
    }
    protected = required["protected_memory"]
    pinned_digest = hashlib.sha256(json.dumps(protected, sort_keys=True).encode()).hexdigest()
    required["protected_digest"] = pinned_digest

    def size():
        # Model-independent conservative byte bound plus framing allowance.
        return len(json.dumps(required, ensure_ascii=False).encode()) + len(job["prompt"].encode()) + 1024

    if size() > budget:
        raise ValueError("Current instruction and pinned memory exceed the configured budget.")
    candidates = [turn for turn in history if turn["id"] != job["id"]
                  and turn["status"] == "completed" and turn["created"] < job["created"]]
    recent = candidates[-4:]
    seen = set()
    query = terms(job["prompt"] + " " + job["resource"])

    def include(bucket, record, content):
        digest = hashlib.sha256(content.encode()).digest()
        if digest in seen:
            return
        required[bucket].append(record)
        if size() > budget:
            required[bucket].pop()
        else:
            seen.add(digest)

    for turn in reversed(recent):
        include("conversation", {key: turn[key] for key in ("id", "prompt", "response")},
                turn["prompt"] + "\n" + turn["response"])
    for record in sorted((row for row in memory if not row["pinned"]),
                         key=lambda row: -len(query & terms(row["name"] + " " + row["body"]))):
        if query & terms(record["name"] + " " + record["body"]):
            include("retrieved_memory", record, record["registry"] + "/" + record["name"] + record["body"])
    for turn in reversed(candidates):
        if turn in recent and any(item["id"] == turn["id"] for item in required["conversation"]):
            continue
        if query & terms(turn["prompt"] + " " + turn["response"]) or turn in recent:
            include("conversation", {
                "id": turn["id"], "prompt_excerpt": turn["prompt"][:360],
                "response_excerpt": turn["response"][:640],
            }, turn["prompt"] + "\n" + turn["response"])
    required["conversation"].sort(key=lambda item: next(
        idx for idx, turn in enumerate(candidates) if turn["id"] == item["id"]))
    return required, size(), len(candidates) - len(required["conversation"]), pinned_digest
