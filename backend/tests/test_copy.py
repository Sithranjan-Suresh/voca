"""No em or en dashes in anything people read: docs, app text, prompts or comments."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUFFIXES = {".md", ".py", ".js", ".jsx", ".css", ".html", ".yml", ".example"}
SKIP = {"node_modules", "dist", ".git", ".venv", "venv"}


def test_no_long_dashes():
    found = [
        f"{path.relative_to(ROOT)}:{number}"
        for path in ROOT.rglob("*")
        if path.suffix in SUFFIXES and not SKIP & set(path.parts)
        for number, line in enumerate(path.read_text("utf-8").splitlines(), 1)
        if re.search("[\u2012-\u2015]", line)
    ]
    assert found == []
