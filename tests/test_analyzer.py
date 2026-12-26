import tempfile
import unittest
from pathlib import Path

from repomap.__main__ import render
from repomap.analyzer import analyze


class AnalyzerTest(unittest.TestCase):
    def test_imports_order_and_escaping(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = Path(tmp, "src", "app")
            pkg.mkdir(parents=True)
            (pkg / "__init__.py").write_text("")
            (pkg / "util.py").write_text('"""</script>"""\n')
            (pkg / "main.py").write_text("from . import util\nif __name__ == '__main__':\n    pass\n")
            (pkg / "broken.py").write_text("def (")
            data = analyze(tmp)

        mods = {m["name"]: m for m in data["modules"]}
        names = [m["name"] for m in data["modules"]]
        self.assertEqual(mods["app.main"]["imports"], ["app.util"])
        self.assertTrue(mods["app.main"]["entry"])
        self.assertLess(names.index("app.util"), names.index("app.main"))
        self.assertEqual(data["skipped"], ["src/app/broken.py"])
        self.assertEqual(render(data).count("</script>"), 1)


if __name__ == "__main__":
    unittest.main()