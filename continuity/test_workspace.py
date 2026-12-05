import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from uuid import uuid4

from continuity.blog_manager import public_page_metadata
from continuity.server import application, work_once
from continuity.workspace import Conflict, Workspace, assemble


class TestWorkspace(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.database = os.environ.get("STOXRA_TEST_POSTGRES", str(Path(private.name) / "test.db"))
        self.db = Workspace(self.database)
        self.addCleanup(self.db.close)
        self.db.init()
        self.project = str(uuid4())
        self.db.project("alice", self.project, "Private")
        self.addCleanup(self.remove_project)
        self.models = {"test": {"input_budget": 3500, "output": 128}}

    def remove_project(self):
        self.db.query("""
            DELETE FROM workspace_events WHERE turn_id IN
                (SELECT id FROM workspace_turns WHERE project=?)
            """, self.project)
        for table in ("workspace_approvals", "workspace_artifacts", "workspace_memory", "workspace_turns"):
            self.db.query(f"DELETE FROM {table} WHERE project=?", self.project)
        self.db.query("DELETE FROM workspace_projects WHERE id=?", self.project)

    def enqueue(self, key, prompt="Review rules"):
        return self.db.enqueue(self.project, key, "blog:example", prompt, "test")

    def test_scoped_memory_with_optimistic_revision(self):
        self.assertEqual(self.db.remember(self.project, "DESIGN_RULES", "header", "brand",
                                          "Exact header", 0, True), 1)
        with self.assertRaises(Conflict):
            self.db.remember(self.project, "DESIGN_RULES", "header", "brand", "Stale", 0)
        self.assertEqual(self.db.memory(self.project)[0]["body"], "Exact header")
        with self.assertRaises(KeyError):
            self.db.authorize("bob", self.project)

    def test_idempotent_retry_and_lease_fencing(self):
        previous = self.enqueue("request")
        self.assertEqual(previous["id"], self.enqueue("request")["id"])
        with self.assertRaises(Conflict):
            self.enqueue("request", "Different operation")
        stale = self.db.claim(lease_seconds=-1)
        self.assertIsNone(self.db.claim())
        self.assertEqual(self.db.turns(self.project)[0]["status"], "uncertain")
        self.db.control(self.project, stale["id"], "resume")
        current = self.db.claim()
        self.assertFalse(self.db.finish(stale, "completed", "Stale result"))
        self.assertTrue(self.db.finish(current, "completed", "Current result"))
        self.assertEqual(self.db.turns(self.project)[0]["response"], "Current result")

    def test_worker_reconstructs_context_under_budget(self):
        self.db.remember(self.project, "MASTER_INSTRUCTIONS", "approval", "approval",
                         "Approval must identify the reviewed revision", 0, True)
        self.enqueue("old", "Review risk")
        old = self.db.claim()
        self.db.finish(old, "completed", "risk " * 2500)
        self.enqueue("new", "Review risk again")

        def model(name, context, prompt, limit):
            self.assertEqual(name, "test")
            self.assertEqual(prompt, "Review risk again")
            self.assertEqual(limit, 128)
            self.assertIn("reviewed revision", context["protected_memory"][0]["body"])
            self.assertIn("response_excerpt", context["conversation"][0])
            return {"id": "response", "status": "completed", "output": [
                {"type": "message", "content": [{"type": "output_text", "text": "Answer"}]}],
                "usage": {"input_tokens": 200, "output_tokens": 5}}

        self.assertTrue(work_once(self.db, self.models, model))
        self.assertEqual(self.db.turns(self.project)[-1]["response"], "Answer")
        self.assertEqual(json.loads(self.db.turns(self.project)[-1]["metrics"])["output_tokens"], 5)
        self.assertEqual(len(self.db.turns(self.project)[0]["response"]), 12500)

    def test_overflow_blocks_instead_of_truncating_protected_state(self):
        job = self.enqueue("protected")
        self.db.remember(self.project, "APPROVAL_REGISTRY", "review", "approval", "a" * 3000, 0, True)
        with self.assertRaisesRegex(ValueError, "pinned memory"):
            assemble(job, self.db.memory(self.project), [], 3500)

    def test_pause_and_cancel(self):
        row = self.enqueue("controls")
        self.db.control(self.project, row["id"], "pause")
        self.assertIsNone(self.db.claim())
        self.db.control(self.project, row["id"], "resume")
        running = self.db.claim()
        self.db.control(self.project, row["id"], "cancel")
        self.assertFalse(self.db.finish(running, "completed", "Late result"))

    def test_approvals_bind_exact_private_preview(self):
        resource = "blog:example"
        digest = self.db.put_artifact(self.project, "preview.html", b"<p>Preview</p>")
        self.assertEqual(self.db.artifact(self.project, digest), b"<p>Preview</p>")
        self.db.remember(self.project, "PAGES_REGISTRY", resource, "artifact", digest, 0)
        with self.assertRaises(KeyError):
            self.db.approve("bob", self.project, resource, 1, digest)
        self.db.approve("alice", self.project, resource, 1, digest)
        self.assertEqual(self.db.approvals(self.project)[0]["current"], 1)
        updated = self.db.put_artifact(self.project, "preview.html", b"<p>Revision</p>")
        self.db.remember(self.project, "PAGES_REGISTRY", resource, "artifact", updated, 1)
        self.assertEqual(self.db.approvals(self.project)[0]["current"], 0)
        with self.assertRaises(Conflict):
            self.db.approve("alice", self.project, resource, 1, updated)

    def test_blog_metadata_strips_untrusted_page_body(self):
        observed = public_page_metadata({"items": [{
            "id": 632, "status": "published", "path": "/example",
            "html": "<script>untrusted()</script>", "css": "html{}",
        }], "page": {"hasMore": True}})
        self.assertEqual(observed, {
            "items": [{"id": 632, "status": "published", "path": "/example"}],
            "has_more": True,
        })

    def test_http_project_authorization(self):
        test = self

        class Config:
            database = test.database
            models = test.models

            def authenticate(self, header):
                return {"Bearer alice": "alice", "Bearer bob": "bob"}.get(header)

        handle = application(Config())

        def get(token):
            statuses = []
            handle({"PATH_INFO": f"/api/{self.project}/state", "REQUEST_METHOD": "GET",
                    "HTTP_AUTHORIZATION": token, "wsgi.input": io.BytesIO()},
                   lambda status, headers: statuses.append(status))
            return statuses[0]

        self.assertEqual(get(""), "401 Unauthorized")
        self.assertEqual(get("Bearer bob"), "404 Not Found")
        self.assertEqual(get("Bearer alice"), "200 OK")
