"""Static checks for the ARC-AGI-2 Kaggle submission notebook.

These checks deliberately never execute the solver, read answers, or call Kaggle.
"""
import json
import unittest
from pathlib import Path


NOTEBOOK = (
    Path(__file__).resolve().parents[1]
    / "notebooks"
    / "arc_agi2_2026_offline_submission.ipynb"
)


class KaggleNotebookSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))

    def test_notebook_structure(self):
        self.assertEqual(self.notebook["nbformat"], 4)
        cells = self.notebook["cells"]
        self.assertTrue(any(cell["cell_type"] == "code" for cell in cells))
        for cell in cells:
            self.assertIsInstance(cell["source"], list)
            for source_line in cell["source"]:
                self.assertIsInstance(source_line, str)
                self.assertFalse(
                    source_line.endswith("\\n"),
                    "Found a literal escaped newline instead of a real line break",
                )

    def test_python_code_compiles(self):
        for index, cell in enumerate(self.notebook["cells"]):
            if cell["cell_type"] != "code":
                continue
            script = "".join(cell["source"])
            with self.subTest(cell=index):
                compile(script, f"{NOTEBOOK}#cell-{index}", "exec")

    def test_submission_contract_is_present(self):
        code_cells = "".join(
            "".join(cell["source"])
            for cell in self.notebook["cells"]
            if cell["cell_type"] == "code"
        )
        for marker in ("submission.json", "attempt_1", "attempt_2"):
            self.assertIn(marker, code_cells)


if __name__ == "__main__":
    unittest.main()
