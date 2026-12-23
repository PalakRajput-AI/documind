import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "core"))

from document_loader import load_document


def test_load_txt(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text("Hello DocuMind", encoding="utf-8")
    assert load_document(str(file)) == "Hello DocuMind"