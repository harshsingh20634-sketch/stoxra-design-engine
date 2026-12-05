"""Run against Chromium with a real local API, SQLite, and a scripted model reply."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
from wsgiref.simple_server import make_server

from playwright.sync_api import sync_playwright

from continuity.server import Configuration, application, work_once
from continuity.workspace import Workspace

TOKEN = "browser-test-only-token-with-32-characters"


def scripted_response(*args):
    return {"status": "completed", "output": [
        {"type": "message", "content": [{"type": "output_text", "text": "Workspace response"}]}
    ]}


def main():
    with TemporaryDirectory() as directory, patch.dict(os.environ, {
        "STOXRA_DATABASE": str(Path(directory) / "workspace.db"),
        "STOXRA_USERS": '{"operator":"' + TOKEN + '"}',
        "STOXRA_MODELS": '{"test":{"window":10000,"input_budget":5000,"output":200}}',
    }):
        config = Configuration()
        db = Workspace(config.database)
        try:
            db.init()
            db.project("operator", "editorial", "Editorial")
            db.put_artifact("editorial", "preview.html", b"<p>Preview</p>")
            with make_server("127.0.0.1", 0, application(config)) as server:
                thread = Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    verify_ui(server.server_port, db, config.models)
                finally:
                    server.shutdown()
        finally:
            db.close()


def verify_ui(port, db, models):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        for width in (390, 1440):
            page = browser.new_page(viewport={"width": width, "height": 900})
            page.goto(f"http://127.0.0.1:{port}")
            page.get_by_label("Access token").fill(TOKEN)
            page.get_by_role("button", name="Sign in").click()
            prompt = f"Test at {width}"
            page.get_by_label("Instruction").fill(prompt)
            page.get_by_role("button", name="Send").click()
            turn = page.locator("article").filter(has_text=prompt)
            turn.get_by_text("queued", exact=True).wait_for()
            assert work_once(db, models, scripted_response)
            turn.get_by_text("Workspace response", exact=True).wait_for()
            page.get_by_text("Artifacts", exact=True).click()
            with page.expect_download() as event:
                page.get_by_role("button", name="Download preview.html").click()
            assert Path(event.value.path()).read_bytes() == b"<p>Preview</p>"
            assert page.evaluate("document.body.scrollWidth <= innerWidth")
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
