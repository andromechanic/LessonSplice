from math import ceil
from pathlib import Path
import re

import pytest

from lessonsplice.docsgen import generated_files, preview_reference
from lessonsplice.registry import COMMANDS
from lessonsplice.script import parse

DOCS = Path(__file__).resolve().parents[1] / "docs"


@pytest.mark.parametrize("name", ("MANUAL.md", "AI_MANUAL.md", "PYPI.md"))
def test_generated_manual_examples(name):
    text = (DOCS / name).read_text(encoding="utf-8")
    assert text == generated_files(DOCS)[name]
    examples = re.findall(r"(?ms)^~~~lesson\n(.*?)\n^~~~$", text)
    assert examples
    for script in examples:
        parse(script, DOCS)


def test_ai_manual_budget():
    text = (DOCS / "AI_MANUAL.md").read_text(encoding="utf-8")
    try:
        import tiktoken
        tokens = len(tiktoken.get_encoding("o200k_base").encode(text))
    except (ImportError, OSError):
        tokens = ceil(len(text) / 4)
    assert tokens <= 3000


def test_every_command_renders(tmp_path):
    files = preview_reference(tmp_path)
    assert {file.stem for file in files} == COMMANDS.keys()
