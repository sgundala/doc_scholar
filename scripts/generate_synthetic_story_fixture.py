from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer


OUTPUT_DIR = Path("output/pdf")
PDF_PATH = OUTPUT_DIR / "synthetic_story_package.pdf"
ANSWER_KEY_PATH = OUTPUT_DIR / "synthetic_story_answer_key.json"


STORY_PAGES = [
    {
        "heading": "Page 1 - Arrival at Brindle Pier",
        "body": [
            "The Lantern at Brindle Pier",
            "On April 14, 1926, Mara Vane arrived in Brindle Pier carrying a brass compass and a blue ledger wrapped in oilcloth.",
            "She rented the attic room above the salt shop on Gull Street and wrote the room number, 3B, beside the date in careful ink.",
            "At dusk she met ferryman Tomas Reed, who warned her that the pier bell had rung by itself every midnight since the winter storm.",
        ],
    },
    {
        "heading": "Page 2 - The Ledger",
        "body": [
            "Section: The Ledger",
            "The blue ledger listed shipments from North Beacon to Brindle Pier, but one column was marked only with the symbol of a seven-pointed star.",
            "Mara noticed that every starred shipment arrived on a Tuesday and vanished from customs records by Thursday morning.",
            "The last complete entry named Captain Elian Rowe and the cargo crate called Orchard Glass.",
        ],
    },
    {
        "heading": "Page 3 - The Keeper's Notes",
        "body": [
            "Section: The Keeper's Notes",
            "Inside the lantern room, retired keeper Agnes Vale kept a notebook tied with red twine.",
            "Agnes told Mara that the lantern prism had cracked on October 3, 1919, the same night Elian Rowe's vessel clipped the black rocks east of the harbor.",
            "She also said the bell rope smelled of clove oil whenever the midnight ringing returned.",
        ],
    },
    {
        "heading": "Page 4 - Market Day",
        "body": [
            "Section: Market Day",
            "On market day, Mara followed the scent of clove oil to a spice stall run by Ivo Mercer, a merchant with a silver cane and one green glove.",
            "Ivo claimed he had never met Captain Rowe, yet he flinched when Mara mentioned Orchard Glass.",
            "Before leaving, Mara bought a folded town map with a circle drawn around Warehouse Nine.",
        ],
    },
    {
        "heading": "Page 5 - Warehouse Nine",
        "body": [
            "Section: Warehouse Nine",
            "Warehouse Nine stood behind the cooper's yard and faced the tidal flats.",
            "Mara found crates stamped with the seven-pointed star and a shipping order dated April 10, 1926.",
            "One crate contained blown glass apples, another held lantern lenses, and a third concealed a small music box engraved with the initials E.R.",
        ],
    },
    {
        "heading": "Page 6 - The Music Box",
        "body": [
            "Section: The Music Box",
            "When Mara wound the music box, it played a tune called The Turning Current, a melody Agnes recognized from lighthouse drills.",
            "Hidden under the mechanism was a note: Ring the bell only when the tide reaches the seventh post.",
            "Tomas later admitted that the seventh post was painted black after the 1919 wreck.",
        ],
    },
    {
        "heading": "Page 7 - The Black Post",
        "body": [
            "Section: The Black Post",
            "At low tide, Mara and Tomas walked to the black post and uncovered a rusted tin cylinder buried in the mud beside it.",
            "Inside were letters from Elian Rowe to Agnes Vale, proving that Orchard Glass was not cargo at all but the code name for evacuees fleeing the quarantine riots in North Beacon.",
            "The letters said Ivo Mercer had agreed to hide the survivors until the governor's patrols withdrew.",
        ],
    },
    {
        "heading": "Page 8 - Midnight Bell",
        "body": [
            "Section: Midnight Bell",
            "That night, the bell rang again at midnight as the tide climbed to the seventh post.",
            "Mara used the brass compass to align the lantern prism fragments and cast a beam toward the tidal flats.",
            "In the light, she saw fresh footprints leading from Warehouse Nine to a sealed skiff painted with North Beacon colors.",
        ],
    },
    {
        "heading": "Page 9 - The Confession",
        "body": [
            "Section: The Confession",
            "Confronted on the pier, Ivo confessed that he had kept the ritual alive to guide the last surviving evacuee, Lina Rowe, Elian's daughter, whenever smugglers brought her medicine.",
            "He feared the town would turn her away if they learned the truth about the quarantine years.",
            "Agnes answered that Brindle Pier owed the Rowe family a debt, because Elian had saved the lantern crew before his ship struck the rocks.",
        ],
    },
    {
        "heading": "Page 10 - Dawn at the Lantern",
        "body": [
            "Section: Dawn at the Lantern",
            "At dawn on April 15, 1926, Mara rewrote the blue ledger so the starred shipments became named rescue passages.",
            "She placed the music box, the compass, and Agnes's red-twine notebook in the lantern archive under a new label: Orchard Glass Archive.",
            "Before sunrise, Lina Rowe stepped onto the pier, and the bell remained silent for the first time in seven winters.",
        ],
    },
]


ANSWER_KEY = {
    "document": "synthetic_story_package.pdf",
    "questions": [
        {
            "id": "q1",
            "type": "fact",
            "question": "What date does Mara Vane arrive in Brindle Pier?",
            "answer": "April 14, 1926",
            "page": 1,
        },
        {
            "id": "q2",
            "type": "fact",
            "question": "What room does Mara rent above the salt shop?",
            "answer": "Room 3B",
            "page": 1,
        },
        {
            "id": "q3",
            "type": "fact",
            "question": "What cargo name appears in the last complete ledger entry?",
            "answer": "Orchard Glass",
            "page": 2,
        },
        {
            "id": "q4",
            "type": "fact",
            "question": "When did the lantern prism crack?",
            "answer": "October 3, 1919",
            "page": 3,
        },
        {
            "id": "q5",
            "type": "fact",
            "question": "Which merchant has a silver cane and one green glove?",
            "answer": "Ivo Mercer",
            "page": 4,
        },
        {
            "id": "q6",
            "type": "fact",
            "question": "Which warehouse is circled on the map?",
            "answer": "Warehouse Nine",
            "page": 4,
        },
        {
            "id": "q7",
            "type": "fact",
            "question": "What tune does the music box play?",
            "answer": "The Turning Current",
            "page": 6,
        },
        {
            "id": "q8",
            "type": "fact",
            "question": "What was Orchard Glass really used as a code name for?",
            "answer": "Evacuees fleeing the quarantine riots in North Beacon",
            "page": 7,
        },
        {
            "id": "q9",
            "type": "fact",
            "question": "Whose daughter is Lina Rowe?",
            "answer": "Captain Elian Rowe's daughter",
            "page": 9,
        },
        {
            "id": "q10",
            "type": "paraphrase",
            "question": "Why did Ivo keep the midnight bell ritual alive?",
            "answer": "To guide Lina Rowe and the smugglers bringing her medicine safely to shore",
            "page": 9,
        },
        {
            "id": "q11",
            "type": "cross_section",
            "question": "Which three items does Mara place in the lantern archive after rewriting the ledger?",
            "answer": "The music box, the brass compass, and Agnes's red-twine notebook",
            "page": 10,
        },
        {
            "id": "q12",
            "type": "cross_section",
            "question": "What two clues connect the midnight bell to the hidden rescue route?",
            "answer": "The note about the seventh post in the music box and the letters hidden beside the black post",
            "page": 6,
        },
    ],
}


def build_pdf() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=letter,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "StoryTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        spaceAfter=16,
    )
    heading_style = ParagraphStyle(
        "PageHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        spaceAfter=14,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=11,
        leading=16,
        spaceAfter=10,
    )

    story = []
    for page_number, page in enumerate(STORY_PAGES, start=1):
        if page_number == 1:
            story.append(Paragraph("Synthetic Retrieval Story Fixture", title_style))
        story.append(Paragraph(page["heading"], heading_style))
        for paragraph in page["body"]:
            story.append(Paragraph(paragraph, body_style))
        story.append(Spacer(1, 0.25 * inch))
        story.append(Paragraph(f"Page {page_number}", body_style))
        if page_number != len(STORY_PAGES):
            story.append(PageBreak())

    doc.build(story)


def build_answer_key() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ANSWER_KEY_PATH.write_text(json.dumps(ANSWER_KEY, indent=2))


if __name__ == "__main__":
    build_pdf()
    build_answer_key()
