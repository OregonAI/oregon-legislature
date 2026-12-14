"""The semantic topic map is retired (owner decision 2026-12-14). Stdlib only, like
test_image.py, so it runs in the same CI job without installing anything.

Seams: the published site's page list (src/build_site.py VIZZES), the files in the repo, and
the workflows. No module may import or name what was removed. The text ban is deliberately
broad: a future line that says "topic map" in an unrelated sense must reword or amend this
test on purpose."""
import ast
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
REMOVED = [
    "src/build_topic_map.py",
    "src/build_measure_embeddings.py",
    "viz/topic-map.html",
    "requirements-embeddings.txt",
]
NAMES = re.compile(r"topic[-_ ]map|build_measure_embeddings|requirements-embeddings",
                   re.IGNORECASE)
# History is allowed to name what it removed.
SCAN = ["src", "tests", "viz", ".github", "Dockerfile", ".dockerignore", ".gitignore",
        "README.md", "AGENTS.md", "llms.txt", "STATUS.md", "_meta/corpus.yml", "scripts",
        "docs", "cookbook"]


def _files():
    for entry in SCAN:
        p = ROOT / entry
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pyc":
                    yield f


class TopicMapIsRetired(unittest.TestCase):
    def test_the_removed_files_are_gone(self):
        for rel in REMOVED:
            self.assertFalse((ROOT / rel).exists(), rel)

    def test_the_site_build_lists_no_topic_map_page(self):
        tree = ast.parse((ROOT / "src/build_site.py").read_text(encoding="utf-8"))
        vizzes = next(n.value for n in tree.body if isinstance(n, ast.Assign)
                      and any(getattr(t, "id", "") == "VIZZES" for t in n.targets))
        files = [ast.literal_eval(e).__getitem__(1) for e in vizzes.elts]
        self.assertNotIn("topic-map.html", files)

    def test_nothing_names_the_removed_pieces(self):
        this = pathlib.Path(__file__).resolve()
        hits = []
        for f in _files():
            if f.resolve() == this:
                continue
            for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace")
                                     .splitlines(), 1):
                if NAMES.search(line):
                    hits.append(f"{f.relative_to(ROOT)}:{n}")
        self.assertEqual(hits, [])

    def test_no_python_module_imports_the_removed_ones(self):
        for f in (ROOT / "src").glob("*.py"):
            for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
                mods = []
                if isinstance(node, ast.Import):
                    mods = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom):
                    mods = [(node.module or "")] + [a.name for a in node.names]
                for m in mods:
                    self.assertNotIn(m.split(".")[-1],
                                     ("build_topic_map", "build_measure_embeddings"), f.name)


if __name__ == "__main__":
    unittest.main()
