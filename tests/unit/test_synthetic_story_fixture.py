from __future__ import annotations

import json
from pathlib import Path

from pypdf import PdfReader


PDF_PATH = Path("output/pdf/synthetic_story_package.pdf")
ANSWER_KEY_PATH = Path("output/pdf/synthetic_story_answer_key.json")


def test_synthetic_story_pdf_has_ten_pages_and_expected_markers():
    reader = PdfReader(str(PDF_PATH))

    assert len(reader.pages) == 10

    first_page_text = reader.pages[0].extract_text()
    last_page_text = reader.pages[-1].extract_text()
    assert "The Lantern at Brindle Pier" in first_page_text
    assert "Page 10" in last_page_text


def test_synthetic_story_answer_key_contains_eval_cases():
    payload = json.loads(ANSWER_KEY_PATH.read_text())

    assert payload["document"] == "synthetic_story_package.pdf"
    assert len(payload["questions"]) >= 12
    assert any(question["type"] == "cross_section" for question in payload["questions"])
