import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("idx", HERE / "build_handoff_current_index.py")
idx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(idx)

class HandoffIndexTests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        (self.root / "handoffs").mkdir()
        (self.root / "handoffs/README.md").write_text("# old\n")
        (self.root / "handoffs/EXAMPLE_HANDOFF_r0001.md").write_text("# Example\n")
        for args in [("init", "-q"), ("config", "user.email", "test@example.com"),
                     ("config", "user.name", "test"), ("add", "."),
                     ("commit", "-qm", "baseline")]:
            subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)
        baseline = subprocess.check_output(["git", "rev-parse", "HEAD"],
                                           cwd=self.root, text=True).strip()
        self.data = {"schema":"HANDOFF_CURRENT_INDEX_V1","baseline_commit":baseline,
                     "projects":[{"id":"test","title":"Test project","primary":"EXAMPLE_HANDOFF_r0001.md",
                                  "primary_label":"r0001","related":[],"status":"인계","next_action":"검증"}]}
        self.save()

    def save(self):
        (self.root/"handoffs/current-index.json").write_text(
            json.dumps(self.data, ensure_ascii=False), encoding="utf-8")

    def render(self):
        original = idx.ROOT
        original_readme = idx.README
        idx.ROOT = self.root
        idx.README = self.root / "handoffs/README.md"
        try:
            return idx.build()
        finally:
            idx.ROOT = original
            idx.README = original_readme

    def test_preserves_history_and_is_idempotent(self):
        result = self.render()
        self.assertIn("# old", result)
        self.assertIn("Test project", result)
        (self.root / "handoffs/README.md").write_text(result)
        self.assertEqual(result, self.render())

    def test_new_document_shown_pending_not_promoted(self):
        (self.root / "handoffs/EXAMPLE_HANDOFF_r0002.md").write_text("# New\n")
        subprocess.run(["git","add","."], cwd=self.root, check=True)
        subprocess.run(["git","commit","-qm","new"], cwd=self.root, check=True)
        text = self.render()
        self.assertIn("EXAMPLE_HANDOFF_r0002.md", text)
        self.assertIn("정본 미분류 / 실제 적용 미확인", text)
        self.assertIn("[r0001](EXAMPLE_HANDOFF_r0001.md)", text)

    def test_subfolder_documents_ignored(self):
        (self.root / "handoffs/TEMPLATES").mkdir()
        (self.root / "handoffs/TEMPLATES/HLD_template.md").write_text("# Template\n")
        (self.root / "handoffs/EXAMPLE_HANDOFF_r0002.md").write_text("# New\n")
        subprocess.run(["git","add","."], cwd=self.root, check=True)
        subprocess.run(["git","commit","-qm","template"], cwd=self.root, check=True)
        text = self.render()
        self.assertNotIn("HLD_template", text)
        self.assertIn("EXAMPLE_HANDOFF_r0002.md", text)

    def test_compact_index_keeps_status_and_related_links(self):
        self.data["projects"][0]["related"] = [{"file":"EXAMPLE_HANDOFF_r0001.md","label":"참조"}]
        self.save()
        page = self.render()
        self.assertIn("| Test project | [r0001]", page)
        self.assertIn("[참조](EXAMPLE_HANDOFF_r0001.md)", page)
        self.assertIn("다음 조치　검증", page)
        self.assertEqual(page.count("<details>"), page.count("</details>"))

    def test_shows_file_name_and_first_upload_time_in_kst(self):
        name = "EXAMPLE_HANDOFF_r0002.md"
        doc = self.root / "handoffs" / name
        for body, when in [("# New\n", "2026-01-01T15:30:00+0000"),
                           ("# Edited\n", "2026-01-05T00:00:00+0000")]:
            doc.write_text(body)
            subprocess.run(["git","add","."], cwd=self.root, check=True)
            subprocess.run(["git","commit","-qm","doc"], cwd=self.root, check=True,
                           env={**os.environ, "GIT_COMMITTER_DATE": when})
        self.assertIn(f"[`{name}`]({name}) · 올린 시간 2026-01-02 00:30", self.render())
        self.data["projects"][0]["related"] = [{"file":name,"label":"참조"}]
        self.save()
        page = self.render()
        self.assertIn(f"[`{name}`]({name}) · 올린 시간 2026-01-02 00:30 · [참조]({name})", page)
        self.assertIn("<br>`EXAMPLE_HANDOFF_r0001.md`<br>올린 시간 ", page)
        self.assertIn(f"- **2026-01-02 00:30**　[`{name}`]({name})", page)

    def test_missing_file_rejected(self):
        self.data["projects"][0]["primary"] = "../missing.md"
        self.save()
        with self.assertRaises(ValueError):
            self.render()

    def test_duplicate_projects_rejected(self):
        self.data["projects"].append(dict(self.data["projects"][0]))
        self.save()
        with self.assertRaises(ValueError):
            self.render()

    def test_damaged_markers_rejected(self):
        (self.root / "handoffs/README.md").write_text(idx.START)
        with self.assertRaises(ValueError):
            self.render()

if __name__ == "__main__":
    unittest.main()
