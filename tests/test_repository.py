"""The repository checks itself: registries, links, pictures and secrets."""
import importlib
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from open_ois import load_config

ROOT = Path(__file__).resolve().parent.parent
FILES = [f for f in ROOT.rglob("*") if f.is_file() and not {".git", "__pycache__", "runs", ".venv"} & set(f.relative_to(ROOT).parts)]


class Repository(unittest.TestCase):
    def test_registries_are_complete(self):
        mods, forms = load_config("modules")["modules"], load_config("formula_registry")["formulas"]
        self.assertEqual([m["id"] for m in mods], [f"M{i:02d}" for i in range(120)])
        self.assertEqual([f["id"] for f in forms], [f"F{i:02d}" for i in range(1, 132)])
        for x in mods + forms:
            if x["code"]:
                mod, name = x["code"].rsplit(".", 1)
                self.assertTrue(callable(getattr(importlib.import_module("open_ois." + mod), name)), x["id"])
        for m in mods:
            self.assertEqual(bool(m["code"]), m["status"] in ("code", "partial"), m["id"])
        self.assertTrue(all(f["formula"] and f["code"] for f in forms))

    def test_local_links_work(self):
        for f in FILES:
            if f.suffix == ".md":
                for link in re.findall(r"\]\(([^)\s]+)\)", f.read_text(encoding="utf-8")):
                    if not link.startswith(("http", "mailto:", "#")):
                        self.assertTrue((f.parent / unquote(link.split("#")[0])).exists(), f"{f.relative_to(ROOT)} -> {link}")

    def test_pictures_are_valid(self):
        pics = [f for f in FILES if f.suffix == ".svg"]
        self.assertGreaterEqual(len(pics), 14)
        for f in pics:
            ET.parse(f)

    def test_no_secrets(self):
        bad = re.compile(r"ghp_\w{20}|github_pat_\w{20}|sk-\w{20}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|(?:password|api_key|secret)\s*[:=]\s*['\"]\w+")
        for f in FILES:
            if f.suffix not in (".pdf", ".png"):
                self.assertIsNone(bad.search(f.read_text(encoding="utf-8")), f)

    def test_code_has_no_account_or_order_calls(self):
        for f in (ROOT / "open_ois").rglob("*.py"):
            self.assertIsNone(re.search(r"place_order|create_order|get_account|account_positions|order_place", f.read_text(encoding="utf-8")), f)


if __name__ == "__main__":
    unittest.main()
