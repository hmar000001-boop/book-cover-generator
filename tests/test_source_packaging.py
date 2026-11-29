from __future__ import annotations

import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.package_source import create_source_zip, source_files  # noqa: E402


class SourceOnlyPackagingTests(unittest.TestCase):
    def test_source_selection_excludes_output_previews_and_binary_artifacts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ".github/workflows").mkdir(parents=True)
            (root / "src").mkdir()
            (root / "tests").mkdir()
            (root / "OUTPUT/KDP").mkdir(parents=True)
            (root / "previews").mkdir()
            (root / "src/generate_cover.py").write_text("print('code')", encoding="utf-8")
            (root / "tests/test_generator.py").write_text("assert True", encoding="utf-8")
            (root / ".github/workflows/build.yml").write_text("name: test", encoding="utf-8")
            (root / "README.md").write_text("readme", encoding="utf-8")
            (root / "requirements.txt").write_text("Pillow", encoding="utf-8")
            (root / "OUTPUT/KDP/cover.png").write_bytes(b"image")
            (root / "previews/cover.jpg").write_bytes(b"preview")
            (root / "src/__pycache__").mkdir()
            (root / "src/__pycache__/generator.pyc").write_bytes(b"cache")

            names = {path.relative_to(root).as_posix() for path in source_files(root)}
            self.assertIn("src/generate_cover.py", names)
            self.assertIn(".github/workflows/build.yml", names)
            self.assertIn("README.md", names)
            self.assertFalse(any(name.startswith("OUTPUT/") for name in names))
            self.assertFalse(any(name.startswith("previews/") for name in names))
            self.assertFalse(any("__pycache__" in name or name.endswith(".pyc") for name in names))

    def test_source_zip_is_clean_and_reproducible_in_structure(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "project"
            root.mkdir()
            (root / "src").mkdir()
            (root / ".github/workflows").mkdir(parents=True)
            (root / "src/generate_cover.py").write_text("print('ok')", encoding="utf-8")
            (root / ".github/workflows/build.yml").write_text("name: build", encoding="utf-8")
            (root / "OUTPUT").mkdir()
            (root / "OUTPUT/cover.png").write_bytes(b"not included")
            (root / "previews").mkdir()
            (root / "previews/cover.jpg").write_bytes(b"not included")
            archive = Path(temp) / "project-source.zip"
            create_source_zip(root, archive)
            with zipfile.ZipFile(archive) as zf:
                names = zf.namelist()
                self.assertTrue(any(name.endswith("src/generate_cover.py") for name in names))
                self.assertTrue(any(name.endswith(".github/workflows/build.yml") for name in names))
                self.assertFalse(any("OUTPUT" in name or "previews" in name for name in names))
                self.assertIsNone(zf.testzip())


if __name__ == "__main__":
    unittest.main(verbosity=2)
